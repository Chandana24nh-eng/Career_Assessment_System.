from flask import Blueprint, request, jsonify
import os
import pdfplumber
from werkzeug.utils import secure_filename
import docx
import re

# spaCy is optional; keyword-based skill extraction works without it.
try:
    import spacy

    try:
        nlp = spacy.load("en_core_web_sm")
    except OSError:
        print("spaCy model not found. Using keyword-based skill extraction.")
        nlp = None

except ImportError:
    print("spaCy is not installed. Using keyword-based skill extraction.")
    nlp = None

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics import jaccard_score
import json

bp = Blueprint('resume', __name__, url_prefix='/api/resume')


# Allowed file extensions
ALLOWED_EXTENSIONS = {'pdf', 'doc', 'docx'}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def extract_text_from_pdf(file_path):
    """Extract text from PDF file using pdfplumber"""
    text = ""
    with pdfplumber.open(file_path) as pdf:
        for page in pdf.pages:
            page_text = page.extract_text()
            if page_text:
                text += page_text
    return text

def extract_text_from_docx(file_path):
    """Extract text from DOCX file using python-docx"""
    doc = docx.Document(file_path)
    text = ""
    for paragraph in doc.paragraphs:
        text += paragraph.text + "\n"
    return text

def extract_text_from_doc(file_path):
    """Extract text from DOC file (converts to text)"""
    # For simplicity, we'll use a text extraction approach
    # In production, you might want to use antiword or other tools
    with open(file_path, 'r', encoding='utf-8', errors='ignore') as file:
        return file.read()

def extract_skills_from_text(text):
    """Extract skills using NLP and keyword matching"""
    # Common technical and non-technical skills
    technical_skills = [
        'python', 'javascript', 'java', 'c++', 'csharp', 'go', 'rust', 'typescript',
        'html', 'css', 'react', 'angular', 'vue', 'nodejs', 'express', 'django',
        'flask', 'spring', 'hibernate', 'mysql', 'postgresql', 'mongodb', 'redis',
        'docker', 'kubernetes', 'aws', 'azure', 'gcp', 'git', 'linux', 'bash',
        'data_structures', 'algorithms', 'system_design', 'api_design', 'microservices',
        'machine_learning', 'deep_learning', 'nlp', 'computer_vision', 'statistics',
        'data_analysis', 'data_visualization', 'pandas', 'numpy', 'scikit_learn',
        'tensorflow', 'pytorch', 'hadoop', 'spark', 'hive', 'kafka', 'elasticsearch'
    ]

    non_technical_skills = [
        'leadership', 'communication', 'teamwork', 'problem_solving', 'critical_thinking',
        'time_management', 'adaptability', 'emotional_intelligence', 'negotiation',
        'conflict_resolution', 'public_speaking', 'writing', 'research', 'analysis',
        'creativity', 'innovation', 'strategic_thinking', 'decision_making', 'ethics',
        'integrity', 'collaboration', 'customer_service', 'sales', 'marketing'
    ]

    # Normalize text
    normalized_text = text.lower()

    # Extract skills using keyword matching
    extracted_skills = []

    for skill in technical_skills + non_technical_skills:
        # Use word boundaries to match complete skills
        pattern = r'\b' + re.escape(skill.replace('_', ' ')) + r'\b'
        if re.search(pattern, normalized_text):
            extracted_skills.append(skill.replace(' ', '_'))

    # Use NLP for more sophisticated skill extraction
    if nlp:
        doc = nlp(text)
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

def extract_experience_from_text(text):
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

def match_job_roles(resume_skills):
    """Match resume skills to job roles based on skill intersection"""
    # Load job roles from dataset
    job_roles_path = os.path.join(os.path.dirname(__file__), '..', '..', 'datasets', 'job_roles.json')

    try:
        with open(job_roles_path, 'r') as f:
            job_roles = json.load(f)
    except FileNotFoundError:
        # If dataset not found, use mock data
        job_roles = [
            {
                "job_role_id": "JR001",
                "job_role_name": "Software Engineer",
                "category": "technical",
                "required_skills": ["python", "javascript", "data_structures", "algorithms", "sql"],
                "skill_weight": {
                    "python": 0.25,
                    "javascript": 0.20,
                    "data_structures": 0.20,
                    "algorithms": 0.15,
                    "sql": 0.20
                },
                "experience_level": "junior"
            },
            {
                "job_role_id": "JR002",
                "job_role_name": "Data Scientist",
                "category": "technical",
                "required_skills": ["python", "machine_learning", "statistics", "data_visualization", "sql"],
                "skill_weight": {
                    "python": 0.20,
                    "machine_learning": 0.25,
                    "statistics": 0.20,
                    "data_visualization": 0.15,
                    "sql": 0.20
                },
                "experience_level": "junior"
            },
            {
                "job_role_id": "JR003",
                "job_role_name": "Project Manager",
                "category": "non-technical",
                "required_skills": ["leadership", "communication", "risk_management", "team_coordination", "agile_methodology"],
                "skill_weight": {
                    "leadership": 0.25,
                    "communication": 0.20,
                    "risk_management": 0.20,
                    "team_coordination": 0.15,
                    "agile_methodology": 0.20
                },
                "experience_level": "senior"
            }
        ]

    matches = []
    for role in job_roles:
        required_skills = set(role['required_skills'])
        resume_skills_set = set(resume_skills)

        # Calculate match percentage
        intersection = required_skills.intersection(resume_skills_set)
        match_percentage = len(intersection) / len(required_skills) * 100 if required_skills else 0

        # Calculate missing skills
        missing_skills = list(required_skills - resume_skills_set)

        matches.append({
            'role': role['job_role_name'],
            'match_percentage': round(match_percentage, 2),
            'missing_skills': missing_skills
        })

    # Sort by match percentage (descending)
    matches.sort(key=lambda x: x['match_percentage'], reverse=True)

    return matches[:5]  # Return top 5 matches

@bp.route('/analyze', methods=['POST'])
def analyze_resume():
    """Analyze uploaded resume and extract skills, experience, and job matches"""
    try:
        if 'resume' not in request.files:
            return jsonify({'error': 'No resume file provided'}), 400

        file = request.files['resume']

        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400

        if not allowed_file(file.filename):
            return jsonify({'error': 'Invalid file type. Please upload PDF or DOCX files.'}), 400

        # Save file temporarily
        filename = secure_filename(file.filename)
        temp_path = os.path.join(os.path.dirname(__file__), 'temp', filename)

        # Create temp directory if it doesn't exist
        os.makedirs(os.path.dirname(temp_path), exist_ok=True)

        file.save(temp_path)

        try:
            # Extract text based on file type
            file_ext = filename.rsplit('.', 1)[1].lower()
            if file_ext == 'pdf':
                text = extract_text_from_pdf(temp_path)
            elif file_ext == 'docx':
                text = extract_text_from_docx(temp_path)
            elif file_ext == 'doc':
                text = extract_text_from_doc(temp_path)
            else:
                return jsonify({'error': 'Unsupported file type'}), 400

            # Extract skills
            skills = extract_skills_from_text(text)

            # Extract experience
            experience_years, projects = extract_experience_from_text(text)

            # Determine suggested track
            technical_skills = [
                'python', 'javascript', 'java', 'c++', 'csharp', 'go', 'rust', 'typescript',
                'html', 'css', 'react', 'angular', 'vue', 'nodejs', 'express', 'django',
                'flask', 'spring', 'hibernate', 'mysql', 'postgresql', 'mongodb', 'redis',
                'docker', 'kubernetes', 'aws', 'azure', 'gcp', 'git', 'linux', 'bash',
                'data_structures', 'algorithms', 'system_design', 'api_design', 'microservices',
                'machine_learning', 'deep_learning', 'nlp', 'computer_vision', 'statistics',
                'data_analysis', 'data_visualization', 'pandas', 'numpy', 'scikit_learn',
                'tensorflow', 'pytorch', 'hadoop', 'spark', 'hive', 'kafka', 'elasticsearch'
            ]

            technical_skill_count = sum(1 for skill in skills if skill in technical_skills)
            non_technical_skill_count = len(skills) - technical_skill_count

            suggested_track = "Technical" if technical_skill_count >= non_technical_skill_count else "Non-Technical"

            # Match to job roles
            job_matches = match_job_roles(skills)

            # Clean up temp file
            os.remove(temp_path)

            return jsonify({
                'skills': skills,
                'experience_years': experience_years,
                'projects': projects,
                'suggested_track': suggested_track,
                'job_matches': job_matches
            })

        except Exception as e:
            # Clean up temp file if error occurs
            if os.path.exists(temp_path):
                os.remove(temp_path)
            raise e

    except Exception as e:
        return jsonify({'error': str(e)}), 500