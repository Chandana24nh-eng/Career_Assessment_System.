from flask import Blueprint, jsonify, request
import json
import os
import random

bp = Blueprint('soft_skills', __name__, url_prefix='/api/softSkills')

def load_job_role_soft_skills(job_role):
    """Load soft skills questions for a specific job role"""
    try:
        # Get the absolute path to the data directory
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        soft_skills_dir = os.path.join(base_dir, 'data', 'soft_skills')

        # Convert job role to filename
        filename = job_role.lower().replace(' ', '_').replace('/', '_') + '.json'
        file_path = os.path.join(soft_skills_dir, filename)

        # If specific job role file doesn't exist, use a generic one
        if not os.path.exists(file_path):
            file_path = os.path.join(soft_skills_dir, 'general.json')

        with open(file_path, 'r') as f:
            data = json.load(f)
            return data.get('questions', {})
    except FileNotFoundError as e:
        print(f"File not found: {e}")
        return {}
    except Exception as e:
        print(f"Error loading soft skills questions: {e}")
        return {}

def get_random_questions(questions, count):
    """Get random questions from a list without repetition"""
    if len(questions) <= count:
        return questions
    return random.sample(questions, count)

@bp.route('', methods=['POST'])
def generate_soft_skills_questions():
    """Generate soft skills questions for selected job role"""
    data = request.get_json()
    user_id = data.get('userId')
    job_role = data.get('jobRole')

    if not user_id or not job_role:
        return jsonify({'error': 'userId and jobRole are required'}), 400

    # Initialize response structure
    response = {
        'assessmentId': f'assessment_{user_id}_{int(random.random()*1000000)}',
        'questions': {
            'easy': [],
            'medium': [],
            'advanced': []
        }
    }

    # Load soft skills questions for the job role
    soft_skills_questions = load_job_role_soft_skills(job_role)

    # Add exactly 4-5 questions from each level with no repetition
    for level in ['easy', 'medium', 'advanced']:
        if level in soft_skills_questions:
            questions = soft_skills_questions[level]
            # Get exactly 4-5 random questions for this level
            question_count = min(random.randint(4, 5), len(questions))
            selected_questions = get_random_questions(questions, question_count)

            # Add job role information to each question
            for question in selected_questions:
                question['jobRole'] = job_role
                response['questions'][level].append(question)

    # Shuffle questions to mix them up and ensure no repetition
    for level in ['easy', 'medium', 'advanced']:
        random.shuffle(response['questions'][level])

    return jsonify(response)