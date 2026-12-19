"""
Resume Parsing Model
This module extracts skills and experience from resumes using NLP techniques
"""
# spaCy is optional; keyword-based extraction works without it.
try:
    import spacy
except ImportError:
    spacy = None
import re
import pdfplumber
import docx
from datetime import datetime
import pymongo
import os

class ResumeParser:
    def __init__(self):
        self.nlp = None
        self.mongo_client = None
        self.db = None
        self.load_spacy_model()

        # Common technical and non-technical skills
        self.technical_skills = [
            'python', 'javascript', 'java', 'c++', 'csharp', 'go', 'rust', 'typescript',
            'html', 'css', 'react', 'angular', 'vue', 'nodejs', 'express', 'django',
            'flask', 'spring', 'hibernate', 'mysql', 'postgresql', 'mongodb', 'redis',
            'docker', 'kubernetes', 'aws', 'azure', 'gcp', 'git', 'linux', 'bash',
            'data_structures', 'algorithms', 'system_design', 'api_design', 'microservices',
            'machine_learning', 'deep_learning', 'nlp', 'computer_vision', 'statistics',
            'data_analysis', 'data_visualization', 'pandas', 'numpy', 'scikit_learn',
            'tensorflow', 'pytorch', 'hadoop', 'spark', 'hive', 'kafka', 'elasticsearch'
        ]

        self.non_technical_skills = [
            'leadership', 'communication', 'teamwork', 'problem_solving', 'critical_thinking',
            'time_management', 'adaptability', 'emotional_intelligence', 'negotiation',
            'conflict_resolution', 'public_speaking', 'writing', 'research', 'analysis',
            'creativity', 'innovation', 'strategic_thinking', 'decision_making', 'ethics',
            'integrity', 'collaboration', 'customer_service', 'sales', 'marketing'
        ]

    def load_spacy_model(self):
        """Load spaCy NLP model if available."""
        if spacy is None:
            print("spaCy is not installed. Using keyword-based skill extraction.")
            self.nlp = None
            return

        try:
            self.nlp = spacy.load("en_core_web_sm")
            print("spaCy model loaded successfully.")
        except OSError:
            print("spaCy model not found. Using keyword-based skill extraction.")
            self.nlp = None

    def connect_to_mongodb(self):
        """Connect to MongoDB for dataset storage"""
        try:
            # Use MongoDB connection string from environment or default
            mongo_uri = os.getenv('MONGODB_URI', 'mongodb://localhost:27017/')
            self.mongo_client = pymongo.MongoClient(mongo_uri)
            self.db = self.mongo_client['career_assessment']
            return True
        except Exception as e:
            print(f"Failed to connect to MongoDB: {e}")
            return False

    def extract_text_from_pdf(self, file_path):
        """Extract text from PDF file using pdfplumber"""
        text = ""
        with pdfplumber.open(file_path) as pdf:
            for page in pdf.pages:
                page_text = page.extract_text()
                if page_text:
                    text += page_text
        return text

    def extract_text_from_docx(self, file_path):
        """Extract text from DOCX file using python-docx"""
        doc = docx.Document(file_path)
        text = ""
        for paragraph in doc.paragraphs:
            text += paragraph.text + "\n"
        return text

    def extract_skills_from_text(self, text):
        """Extract skills using NLP and keyword matching"""
        # Normalize text
        normalized_text = text.lower()

        # Extract skills using keyword matching
        extracted_skills = []

        for skill in self.technical_skills + self.non_technical_skills:
            # Use word boundaries to match complete skills
            pattern = r'\b' + re.escape(skill.replace('_', ' ')) + r'\b'
            if re.search(pattern, normalized_text):
                extracted_skills.append(skill.replace(' ', '_'))

        # Use NLP for more sophisticated skill extraction if available
        if self.nlp:
            doc = self.nlp(text)
            for ent in doc.ents:
                if ent.label_ in ['ORG', 'PRODUCT', 'WORK_OF_ART', 'LAW', 'LANGUAGE']:
                    # Check if entity resembles a skill
                    entity_text = ent.text.lower().replace(' ', '_')
                    if len(entity_text) > 2:  # Avoid very short entities
                        if entity_text not in extracted_skills:
                            extracted_skills.append(entity_text)

        # Remove duplicates and normalize
        unique_skills = list(set([skill.lower().strip() for skill in extracted_skills if len(skill) > 1]))

        return unique_skills

    def extract_experience_from_text(self, text):
        """Extract years of experience and roles from text"""
        # Look for patterns like "X years of experience" or "X+ years"
        years_pattern = r'(\d{1,2})\s*(?:\+)?\s*(?:years?|yrs?)\s*(?:of|experience)'
        years_matches = re.findall(years_pattern, text, re.IGNORECASE)

        years = 0
        if years_matches:
            years = max([int(y) for y in years_matches])

        # Extract role titles (simplified approach)
        # Look for common job titles in the text
        job_titles = [
            'engineer', 'developer', 'analyst', 'manager', 'director', 'associate',
            'specialist', 'consultant', 'architect', 'scientist', 'designer', 'tester',
            'coordinator', 'administrator', 'executive', 'lead', 'intern', 'advisor'
        ]

        found_roles = []
        for title in job_titles:
            if re.search(r'\b' + title + r'\b', text, re.IGNORECASE):
                found_roles.append(title)

        return years, len(found_roles)

    def parse_resume(self, file_path):
        """Parse a resume file and extract relevant information"""
        # Determine file type and extract text
        if file_path.lower().endswith('.pdf'):
            text = self.extract_text_from_pdf(file_path)
        elif file_path.lower().endswith('.docx'):
            text = self.extract_text_from_docx(file_path)
        else:
            raise ValueError("Unsupported file type. Please provide PDF or DOCX file.")

        # Extract skills
        skills = self.extract_skills_from_text(text)

        # Extract experience
        experience_years, projects = self.extract_experience_from_text(text)

        # Determine suggested track
        technical_skills = [skill for skill in skills if skill in self.technical_skills]
        non_technical_skills = [skill for skill in skills if skill in self.non_technical_skills]

        suggested_track = "Technical" if len(technical_skills) >= len(non_technical_skills) else "Non-Technical"

        # Create result
        result = {
            "skills": skills,
            "experience_years": experience_years,
            "projects": projects,
            "suggested_track": suggested_track,
            "technical_skills_count": len(technical_skills),
            "non_technical_skills_count": len(non_technical_skills),
            "file_path": file_path,
            "parsed_at": datetime.utcnow().isoformat()
        }

        # Store in MongoDB if connected
        if self.db is not None:
            collection = self.db['resume_parsing_results']
            collection.insert_one(result)

        return result

    def analyze_resume_for_job_match(self, resume_data, job_requirements):
        """Analyze how well a resume matches job requirements"""
        resume_skills = set(resume_data.get('skills', []))
        required_skills = set(job_requirements.get('required_skills', []))

        # Calculate match percentage
        intersection = resume_skills.intersection(required_skills)
        match_percentage = len(intersection) / len(required_skills) * 100 if required_skills else 0

        # Calculate missing skills
        missing_skills = list(required_skills - resume_skills)

        # Calculate additional skills
        additional_skills = list(resume_skills - required_skills)

        analysis = {
            "match_percentage": round(match_percentage, 2),
            "missing_skills": missing_skills,
            "additional_skills": additional_skills,
            "total_resume_skills": len(resume_skills),
            "total_required_skills": len(required_skills),
            "analysis_date": datetime.utcnow().isoformat()
        }

        return analysis

# Initialize the resume parser
resume_parser = ResumeParser()