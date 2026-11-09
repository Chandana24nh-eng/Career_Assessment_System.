#!/usr/bin/env python3
"""
Career Coach Chatbot Service
Analyzes job roles, skills, and resumes to provide career guidance
"""
import json
import sys
import os
import re
import random
from flask import Flask, request, jsonify
from flask_cors import CORS
import nltk
from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize
from nltk.stem import WordNetLemmatizer
import spacy
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import pandas as pd
from collections import defaultdict

# Load spaCy model with proper error handling
try:
    nlp = spacy.load("en_core_web_sm")
except OSError:
    print("spaCy model 'en_core_web_sm' not found. Please install it using: python -m spacy download en_core_web_sm")
    print("Exiting...")
    sys.exit(1)

class CareerCoachChatbot:
    def __init__(self):
        """Initialize the career coach chatbot"""
        self.job_roles_data = {}
        self.skills_data = {}
        self.resume_data = {}
        self.chat_history = {}

        # Load job roles and skills data
        self._load_job_roles_data()
        self._load_skills_data()

        # Initialize NLP components
        try:
            nltk.data.find('tokenizers/punkt')
        except LookupError:
            nltk.download('punkt')

        try:
            nltk.data.find('corpora/stopwords')
        except LookupError:
            nltk.download('stopwords')

        try:
            nltk.data.find('corpora/wordnet')
        except LookupError:
            nltk.download('wordnet')

        self.lemmatizer = WordNetLemmatizer()
        self.stop_words = set(stopwords.words('english'))

    def _load_job_roles_data(self):
        """Load job roles and their required skills from data files"""
        base_dir = os.path.join(os.path.dirname(__file__), "..")

        # Load technical job roles
        technical_file = os.path.join(base_dir, "data", "job_roles", "technical.json")
        if os.path.exists(technical_file):
            with open(technical_file, 'r') as f:
                technical_data = json.load(f)
                # Check if data has 'roles' key (new format) or is directly an array (old format)
                if isinstance(technical_data, dict) and 'roles' in technical_data:
                    roles = technical_data['roles']
                else:
                    roles = technical_data

                for role in roles:
                    self.job_roles_data[role['job_role_id']] = {
                        'name': role['job_role_name'],
                        'skills': role['required_skills'],
                        'category': 'technical',
                        'description': role.get('description', ''),
                        'responsibilities': role.get('responsibilities', [])
                    }

        # Load non-technical job roles
        non_technical_file = os.path.join(base_dir, "data", "job_roles", "non_technical.json")
        if os.path.exists(non_technical_file):
            with open(non_technical_file, 'r') as f:
                non_technical_data = json.load(f)
                # Check if data has 'roles' key (new format) or is directly an array (old format)
                if isinstance(non_technical_data, dict) and 'roles' in non_technical_data:
                    roles = non_technical_data['roles']
                else:
                    roles = non_technical_data

                for role in roles:
                    self.job_roles_data[role['job_role_id']] = {
                        'name': role['job_role_name'],
                        'skills': role['required_skills'],
                        'category': 'non-technical',
                        'description': role.get('description', ''),
                        'responsibilities': role.get('responsibilities', [])
                    }

    def _load_skills_data(self):
        """Load skills and their related job roles from datasets"""
        base_dir = os.path.join(os.path.dirname(__file__), "..")

        # Load skills from main skills file
        skills_file = os.path.join(base_dir, "data", "skills.json")
        if os.path.exists(skills_file):
            with open(skills_file, 'r') as f:
                self.skills_data = json.load(f)

        # Load additional skills data from various sources
        datasets_dir = os.path.join(base_dir, "datasets")
        if os.path.exists(datasets_dir):
            for filename in os.listdir(datasets_dir):
                if filename.endswith('.json'):
                    filepath = os.path.join(datasets_dir, filename)
                    try:
                        with open(filepath, 'r') as f:
                            data = json.load(f)
                            if isinstance(data, dict):
                                self.skills_data.update(data)
                    except:
                        continue

        # Also load from data/skills directory
        data_skills_dir = os.path.join(base_dir, "data", "skills")
        if os.path.exists(data_skills_dir):
            for subdir in ['technical', 'non_technical']:
                subdir_path = os.path.join(data_skills_dir, subdir)
                if os.path.exists(subdir_path):
                    for filename in os.listdir(subdir_path):
                        if filename.endswith('.json'):
                            filepath = os.path.join(subdir_path, filename)
                            try:
                                with open(filepath, 'r') as f:
                                    skill_data = json.load(f)
                                    skill_name = filename.replace('.json', '')
                                    if skill_name not in self.skills_data:
                                        self.skills_data[skill_name] = skill_data
                            except:
                                continue

    def _preprocess_text(self, text):
        """Preprocess text for NLP analysis"""
        # Convert to lowercase
        text = text.lower()

        # Tokenize
        tokens = word_tokenize(text)

        # Remove stopwords and lemmatize
        processed_tokens = []
        for token in tokens:
            if token.isalpha() and token not in self.stop_words:
                processed_tokens.append(self.lemmatizer.lemmatize(token))

        return ' '.join(processed_tokens)

    def analyze_job_role(self, job_role_input):
        """
        Analyze a job role and return required skills

        Args:
            job_role_input (str): The job role to analyze

        Returns:
            dict: Analysis results
        """
        # Normalize input
        normalized_input = job_role_input.strip().lower()

        # Find matching job role
        matched_role = None
        matched_id = None

        for role_id, role_data in self.job_roles_data.items():
            if normalized_input in role_data['name'].lower() or role_data['name'].lower() in normalized_input:
                matched_role = role_data
                matched_id = role_id
                break

        if not matched_role:
            # Try partial matching
            for role_id, role_data in self.job_roles_data.items():
                if normalized_input in role_data['name'].replace(' ', '').lower() or \
                   role_data['name'].replace(' ', '').lower() in normalized_input:
                    matched_role = role_data
                    matched_id = role_id
                    break

        if not matched_role:
            # Return closest matches if exact match not found
            matches = []
            for role_id, role_data in self.job_roles_data.items():
                if normalized_input in role_data['name'].lower():
                    matches.append(role_data['name'])

            if matches:
                return {
                    'success': False,
                    'message': f"Job role '{job_role_input}' not found exactly. Did you mean one of these: {', '.join(matches[:5])}?",
                    'suggestions': matches[:5]
                }
            else:
                return {
                    'success': False,
                    'message': f"Job role '{job_role_input}' not found in the dataset.",
                    'available_roles': [role_data['name'] for role_data in self.job_roles_data.values()][:10]
                }

        # Return job role analysis
        return {
            'success': True,
            'job_role': matched_role['name'],
            'job_role_id': matched_id,
            'category': matched_role['category'],
            'description': matched_role['description'],
            'required_skills': matched_role['skills'],
            'total_skills': len(matched_role['skills']),
            'message': f"Analysis for {matched_role['name']} role:"
        }

    def analyze_skills(self, skills_input):
        """
        Analyze skills and find where they appear in job roles

        Args:
            skills_input (str or list): Skills to analyze

        Returns:
            dict: Analysis results
        """
        if isinstance(skills_input, str):
            # Split and normalize skills
            skills_list = [s.strip().lower() for s in skills_input.split(',')]
        else:
            skills_list = [s.lower() for s in skills_input]

        results = {
            'analyzed_skills': skills_list,
            'jobs_found': {},
            'summary': {}
        }

        for skill in skills_list:
            # Find jobs that require this skill
            jobs_with_skill = []

            for role_id, role_data in self.job_roles_data.items():
                # Check if skill is in required skills
                for required_skill in role_data['skills']:
                    if skill in required_skill.lower():
                        jobs_with_skill.append({
                            'job_role_id': role_id,
                            'job_role_name': role_data['name'],
                            'category': role_data['category'],
                            'matched_skill': required_skill
                        })

            results['jobs_found'][skill] = jobs_with_skill
            results['summary'][skill] = {
                'job_count': len(jobs_with_skill),
                'jobs': [job['job_role_name'] for job in jobs_with_skill]
            }

        return {
            'success': True,
            'skill_analysis': results,
            'message': f"Found {sum(len(jobs) for jobs in results['jobs_found'].values())} job roles that require the specified skills."
        }

    def analyze_resume(self, resume_text):
        """
        Analyze a resume and extract skills and job suitability

        Args:
            resume_text (str): The resume text to analyze

        Returns:
            dict: Resume analysis results
        """
        # Process resume text with spaCy
        doc = nlp(resume_text)

        # Extract skills from resume
        extracted_skills = []

        # Look for potential skills in the text
        # This is a simplified approach - in practice, you'd use a trained model
        # or a comprehensive skills database
        for token in doc:
            if token.pos_ in ['NOUN', 'PROPN'] and len(token.text) > 3:
                # Check if this might be a skill by comparing with known skills
                for role_id, role_data in self.job_roles_data.items():
                    for skill in role_data['skills']:
                        if token.text.lower() in skill.lower() or skill.lower() in token.text.lower():
                            if skill not in extracted_skills:
                                extracted_skills.append(skill)

        # Alternative approach: look for common skill patterns
        skill_patterns = [
            r'\b(?:programming|coding|developing|designing|managing|leading|analyzing|testing)\b',
            r'\b(?:python|java|javascript|react|angular|node|sql|mysql|mongodb|aws|azure|docker|git)\b',
            r'\b(?:communication|leadership|problem[-\s]solving|teamwork|adaptability|creativity)\b'
        ]

        for pattern in skill_patterns:
            matches = re.findall(pattern, resume_text, re.IGNORECASE)
            for match in matches:
                if match.lower() not in extracted_skills:
                    extracted_skills.append(match.lower())

        # Identify potential job roles based on skills match
        job_matches = []
        for role_id, role_data in self.job_roles_data.items():
            match_count = 0
            for skill in extracted_skills:
                for required_skill in role_data['skills']:
                    if skill.lower() in required_skill.lower():
                        match_count += 1
                        break

            if match_count > 0:
                match_percentage = (match_count / len(role_data['skills'])) * 100
                job_matches.append({
                    'job_role_name': role_data['name'],
                    'job_role_id': role_id,
                    'match_percentage': round(match_percentage, 2),
                    'matching_skills_count': match_count,
                    'total_required_skills': len(role_data['skills'])
                })

        # Sort by match percentage
        job_matches.sort(key=lambda x: x['match_percentage'], reverse=True)

        return {
            'success': True,
            'extracted_skills': extracted_skills,
            'potential_jobs': job_matches[:10],  # Top 10 matches
            'skill_count': len(extracted_skills),
            'resume_summary': f"Resume contains {len(extracted_skills)} skills and matches {len(job_matches)} job roles."
        }

    def _provide_score_based_guidance(self, assessment_results):
        """
        Provide guidance based on assessment results and scores

        Args:
            assessment_results (dict): Assessment results with scores

        Returns:
            dict: Guidance based on assessment results
        """
        if not assessment_results:
            return {
                'success': True,
                'message': 'No assessment results available for personalized guidance.'
            }

        overall_score = assessment_results.get('overallScore', 0)
        difficulty_performance = assessment_results.get('difficultyPerformance', {})
        weak_areas = assessment_results.get('weakAreas', [])
        strong_areas = assessment_results.get('strongAreas', [])

        guidance = f"Based on your assessment results:\n\n"
        guidance += f"• Overall Score: {overall_score}%\n"

        if weak_areas:
            guidance += f"• Areas needing improvement: {', '.join(weak_areas)}\n"
        else:
            guidance += "• Great job! No significant weak areas identified.\n"

        if strong_areas:
            guidance += f"• Strong areas: {', '.join(strong_areas)}\n"

        # Provide recommendations based on score
        if overall_score >= 80:
            guidance += "\n🎉 Excellent performance! You're well-suited for advanced roles. Consider exploring leadership opportunities or specialized roles."
        elif overall_score >= 60:
            guidance += "\n👍 Good performance! Focus on strengthening your weak areas to reach the next level."
        else:
            guidance += "\n💪 Keep practicing! Focus on foundational concepts and gradually work towards more advanced topics."

        # Provide specific skill recommendations
        skills = assessment_results.get('skills', [])
        if skills:
            guidance += f"\nBased on your skills ({', '.join(skills[:3])}), I recommend:"

            # Find job roles that match these skills
            matching_jobs = []
            for role_id, role_data in self.job_roles_data.items():
                match_count = 0
                for skill in skills:
                    for required_skill in role_data['skills']:
                        if skill.lower() in required_skill.lower():
                            match_count += 1
                            break
                if match_count > 0:
                    matching_jobs.append({
                        'job': role_data['name'],
                        'match_percent': round((match_count / len(role_data['skills'])) * 100, 1)
                    })

            # Sort by match percentage
            matching_jobs.sort(key=lambda x: x['match_percent'], reverse=True)

            if matching_jobs:
                guidance += f"\n\nCareer recommendations based on your skills:\n"
                for job in matching_jobs[:3]:  # Top 3 matches
                    guidance += f"• {job['job']} ({job['match_percent']}% match)\n"

        return {
            'success': True,
            'message': guidance,
            'assessment_insights': {
                'overall_score': overall_score,
                'weak_areas': weak_areas,
                'strong_areas': strong_areas
            }
        }

    def _analyze_skill_gaps_from_assessment(self, assessment_results):
        """
        Analyze skill gaps based on assessment results

        Args:
            assessment_results (dict): Assessment results with scores

        Returns:
            dict: Skill gap analysis
        """
        if not assessment_results:
            return {
                'success': True,
                'message': 'No assessment results available for skill gap analysis.'
            }

        overall_score = assessment_results.get('overallScore', 0)
        weak_areas = assessment_results.get('weakAreas', [])
        strong_areas = assessment_results.get('strongAreas', [])
        skills = assessment_results.get('skills', [])
        job_role = assessment_results.get('jobRole', '')

        analysis = "Skill Gap Analysis:\n\n"

        if weak_areas:
            analysis += f"⚠️ Weak Areas to Address:\n"
            for area in weak_areas:
                analysis += f"• {area}\n"
            analysis += "\n"

        if strong_areas:
            analysis += f"✅ Strong Areas to Leverage:\n"
            for area in strong_areas:
                analysis += f"• {area}\n"
            analysis += "\n"

        analysis += f"Overall Performance: {overall_score}%\n\n"

        # Suggest specific improvements
        if weak_areas:
            analysis += "🎯 Recommended Improvements:\n"
            for area in weak_areas:
                if 'easy' in area:
                    analysis += "• Review fundamental concepts and practice basic problems\n"
                elif 'medium' in area:
                    analysis += "• Work on intermediate-level challenges and case studies\n"
                elif 'advanced' in area:
                    analysis += "• Tackle complex problems and explore advanced topics\n"

        # If user has a target job role, suggest specific skills
        missing_skills = []  # Initialize to avoid undefined variable
        if job_role and skills:
            analysis += f"\nBased on your target role '{job_role}':\n"
            # Find skills required for the job that the user might be lacking
            for role_id, role_data in self.job_roles_data.items():
                if job_role.lower() in role_data['name'].lower():
                    role_skills = set([s.lower() for s in role_data['skills']])
                    user_skills = set([s.lower() for s in skills])
                    missing_skills = role_skills - user_skills

                    if missing_skills:
                        analysis += f"\nMissing skills for {role_data['name']}:\n"
                        for skill in list(missing_skills)[:5]:  # Show first 5 missing skills
                            analysis += f"• {skill}\n"
                    else:
                        analysis += f"\n✅ You have all the key skills for {role_data['name']}!\n"
                    break

        return {
            'success': True,
            'message': analysis,
            'skill_gaps': {
                'weak_areas': weak_areas,
                'missing_skills': list(missing_skills),
                'overall_score': overall_score
            }
        }

    def _provide_general_guidance_with_assessment(self, assessment_results):
        """
        Provide general guidance incorporating assessment results

        Args:
            assessment_results (dict): Assessment results with scores

        Returns:
            dict: General guidance with assessment context
        """
        overall_score = assessment_results.get('overallScore', 0)
        weak_areas = assessment_results.get('weakAreas', [])
        strong_areas = assessment_results.get('strongAreas', [])
        skills = assessment_results.get('skills', [])

        guidance = "Here's your personalized career guidance based on your assessment results:\n\n"

        # Overall performance
        if overall_score >= 80:
            guidance += f"🏆 Outstanding Performance ({overall_score}%): You're ready for challenging roles!\n"
        elif overall_score >= 60:
            guidance += f"👍 Good Performance ({overall_score}%): You're on the right track!\n"
        else:
            guidance += f"💡 Development Phase ({overall_score}%): Keep working to strengthen your skills!\n"

        # Strengths and areas for improvement
        if strong_areas:
            guidance += f"\n🌟 Your Strengths: {', '.join(strong_areas)}\n"

        if weak_areas:
            guidance += f"\n🔍 Areas to Improve: {', '.join(weak_areas)}\n"

        # Career path suggestions
        if skills:
            guidance += f"\nBased on your skills ({', '.join(skills[:3])}), consider exploring these paths:\n"

            # Find relevant job roles
            matching_roles = []
            for role_id, role_data in self.job_roles_data.items():
                match_count = 0
                for skill in skills:
                    for required_skill in role_data['skills']:
                        if skill.lower() in required_skill.lower():
                            match_count += 1
                            break
                if match_count > 0:
                    matching_roles.append({
                        'name': role_data['name'],
                        'match': round((match_count / len(role_data['skills'])) * 100, 1),
                        'category': role_data['category']
                    })

            matching_roles.sort(key=lambda x: x['match'], reverse=True)

            for role in matching_roles[:3]:
                guidance += f"• {role['name']} - {role['match']}% match ({role['category']})\n"

        # Learning recommendations
        guidance += "\n📚 Learning Recommendations:\n"
        if overall_score < 60:
            guidance += "• Focus on foundational concepts\n• Practice regularly with hands-on exercises\n• Seek mentorship or tutoring if needed\n"
        elif overall_score < 80:
            guidance += "• Continue building on your strengths\n• Target your weak areas with focused study\n• Work on real-world projects\n"
        else:
            guidance += "• Explore advanced topics and certifications\n• Consider mentoring others\n• Take on leadership opportunities\n"

        return {
            'success': True,
            'message': guidance
        }

    def chat_response(self, user_message, session_id=None, context=None):
        """
        Generate a chat response based on user message

        Args:
            user_message (str): User's message
            session_id (str): Session identifier (optional)
            context (dict): Contextual information (optional)

        Returns:
            dict: Chat response
        """
        # Preprocess the message
        processed_msg = self._preprocess_text(user_message.lower())

        # Get assessment context if available
        assessment_results = context.get('assessmentResults') if context else None

        # Determine intent with more comprehensive keyword matching
        if any(word in processed_msg for word in ['job role', 'job', 'role', 'analyze job', 'position', 'career', 'career path']):
            # Extract job role from message
            job_role = self._extract_job_role_from_message(user_message)
            if job_role:
                return self.analyze_job_role(job_role)
            else:
                return {
                    'success': False,
                    'message': 'Please specify a job role to analyze. For example: "Analyze Software Engineer role"'
                }

        elif any(word in processed_msg for word in ['skill', 'skills', 'analyze skills', 'find jobs', 'competency', 'competencies', 'technical skill']):
            # Extract skills from message
            skills = self._extract_skills_from_message(user_message)
            if skills:
                return self.analyze_skills(skills)
            else:
                return {
                    'success': False,
                    'message': 'Please specify skills to analyze. For example: "Analyze Python, JavaScript, and React skills"'
                }

        elif any(word in processed_msg for word in ['resume', 'cv', 'analyze resume', 'profile', 'background']):
            # This would require the resume text to be provided separately
            return {
                'success': False,
                'message': 'To analyze a resume, please provide the resume text. For example: "Analyze resume: [your resume text here]"'
            }

        elif any(word in processed_msg for word in ['score', 'performance', 'assessment', 'result', 'grade', 'test', 'exam', 'overall', 'percentage', 'percentage score']):
            # Handle assessment results context
            if assessment_results:
                return self._provide_score_based_guidance(assessment_results)
            else:
                return {
                    'success': True,
                    'message': 'I can provide personalized guidance based on your assessment results. Your results will help me suggest areas for improvement and career recommendations.'
                }

        elif any(word in processed_msg for word in ['improve', 'better', 'weak', 'gap', 'skill gap', 'need to learn', 'what to improve', 'enhance', 'strengthen', 'improvement', 'development']):
            # Handle skill gap analysis
            if assessment_results:
                return self._analyze_skill_gaps_from_assessment(assessment_results)
            else:
                return {
                    'success': True,
                    'message': 'I can analyze your skill gaps based on your assessment results. Complete an assessment to get personalized improvement recommendations.'
                }

        elif any(word in processed_msg for word in ['recommend', 'suggestion', 'advice', 'guidance', 'path', 'career advice', 'career suggestion', 'career path']):
            # Provide career recommendations
            if assessment_results:
                return self._provide_general_guidance_with_assessment(assessment_results)
            else:
                return {
                    'success': True,
                    'message': 'I can provide personalized career recommendations based on your assessment results. Complete an assessment to get tailored advice.'
                }

        else:
            # General conversation - include assessment context if available
            if assessment_results:
                # Check if user is asking general questions that could benefit from assessment context
                if any(word in processed_msg for word in ['how am i doing', 'how did i do', 'my progress', 'my performance', 'feedback', 'analysis', 'review']):
                    return self._provide_score_based_guidance(assessment_results)
                elif any(word in processed_msg for word in ['what should i work on', 'what should i focus on', 'next steps', 'next step', 'improve', 'work on']):
                    return self._analyze_skill_gaps_from_assessment(assessment_results)
                else:
                    return self._provide_general_guidance_with_assessment(assessment_results)
            else:
                responses = [
                    "I can help you with job role analysis, skills analysis, and resume analysis. Try asking me to analyze a specific job role or skills.",
                    "I can tell you what skills are required for different job roles. Just ask me to analyze a job role.",
                    "I can also analyze skills and show you which job roles require those skills. What would you like to know?"
                ]
                return {
                    'success': True,
                    'message': random.choice(responses),
                    'help': 'Try commands like: "Analyze Software Engineer role" or "Analyze Python, Java skills"'
                }

    def _extract_job_role_from_message(self, message):
        """Extract job role from user message"""
        # Look for patterns like "analyze [job role]" or "[job role] role"
        patterns = [
            r'analyze\s+([a-zA-Z\s]+?)(?:\s+role|$)',
            r'([a-zA-Z\s]+?)\s+role',
            r'job\s+for\s+([a-zA-Z\s]+)',
        ]

        for pattern in patterns:
            match = re.search(pattern, message, re.IGNORECASE)
            if match:
                return match.group(1).strip()

        return None

    def _extract_skills_from_message(self, message):
        """Extract skills from user message"""
        # Look for patterns like "analyze [skill1, skill2, skill3] skills"
        patterns = [
            r'analyze\s+(.+?)\s+skills?',
            r'skills?\s+for\s+(.+)',
            r'find\s+jobs?\s+for\s+(.+)',
        ]

        for pattern in patterns:
            match = re.search(pattern, message, re.IGNORECASE)
            if match:
                skills_text = match.group(1).strip()
                # Split by comma or 'and'
                skills = re.split(r',|\sand\s', skills_text)
                return [skill.strip() for skill in skills if skill.strip()]

        return None


# Flask app for the microservice
app = Flask(__name__)
CORS(app)
career_coach = CareerCoachChatbot()

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({"status": "healthy", "service": "career-coach-chatbot"})

@app.route('/analyze_job_role', methods=['POST'])
def analyze_job_role():
    """Analyze a job role and return required skills"""
    try:
        data = request.get_json()
        job_role = data.get('job_role')

        if not job_role:
            return jsonify({"error": "job_role is required"}), 400

        result = career_coach.analyze_job_role(job_role)
        return jsonify(result)

    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/analyze_skills', methods=['POST'])
def analyze_skills():
    """Analyze skills and find related job roles"""
    try:
        data = request.get_json()
        skills = data.get('skills')

        if not skills:
            return jsonify({"error": "skills is required"}), 400

        result = career_coach.analyze_skills(skills)
        return jsonify(result)

    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/analyze_resume', methods=['POST'])
def analyze_resume():
    """Analyze a resume and extract skills/jobs"""
    try:
        data = request.get_json()
        resume_text = data.get('resume_text')

        if not resume_text:
            return jsonify({"error": "resume_text is required"}), 400

        result = career_coach.analyze_resume(resume_text)
        return jsonify(result)

    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/chat', methods=['POST'])
def chat():
    """Chat with the career coach"""
    try:
        data = request.get_json()
        message = data.get('message')
        session_id = data.get('session_id')
        context = data.get('context', {})

        if not message:
            return jsonify({"error": "message is required"}), 400

        result = career_coach.chat_response(message, session_id, context)
        return jsonify(result)

    except Exception as e:
        return jsonify({"error": str(e)}), 500

def main():
    """Main function to run the service"""
    print("Starting Career Coach Chatbot service...")
    print("Service will be available at http://localhost:5006")
    app.run(host='0.0.0.0', port=5006, debug=False)

if __name__ == "__main__":
    main()