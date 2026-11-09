from flask import Blueprint, jsonify, request
from datetime import datetime

bp = Blueprint('submit', __name__, url_prefix='/api/submitAnswers')

# In-memory storage for assessments (in production, use a database)
assessments = {}

@bp.route('', methods=['POST'])
def submit_assessment():
    """Submit user answers for an assessment"""
    data = request.get_json()
    assessment_id = data.get('assessmentId')
    answers = data.get('answers')
    time_tracking = data.get('timeTracking')

    if not assessment_id or not answers:
        return jsonify({'error': 'assessmentId and answers are required'}), 400

    # Store the assessment data
    assessments[assessment_id] = {
        'answers': answers,
        'timeTracking': time_tracking,
        'completedAt': datetime.utcnow().isoformat()
    }

    return jsonify({'message': 'Assessment submitted successfully'})

@bp.route('/coding', methods=['POST'])
def submit_coding_solutions():
    """Submit user coding task solutions"""
    data = request.get_json()
    assessment_id = data.get('assessmentId')
    solutions = data.get('solutions')

    if not assessment_id or not solutions:
        return jsonify({'error': 'assessmentId and solutions are required'}), 400

    # Store or update the coding solutions
    if assessment_id not in assessments:
        assessments[assessment_id] = {}

    assessments[assessment_id]['solutions'] = solutions
    assessments[assessment_id]['codingSubmittedAt'] = datetime.utcnow().isoformat()

    return jsonify({'message': 'Coding solutions submitted successfully'})

@bp.route('/soft-skills', methods=['POST'])
def submit_soft_skills_answers():
    """Submit user soft skills answers"""
    data = request.get_json()
    assessment_id = data.get('assessmentId')
    answers = data.get('answers')

    if not assessment_id or not answers:
        return jsonify({'error': 'assessmentId and answers are required'}), 400

    # Store or update the soft skills answers
    if assessment_id not in assessments:
        assessments[assessment_id] = {}

    assessments[assessment_id]['softSkillsAnswers'] = answers
    assessments[assessment_id]['softSkillsSubmittedAt'] = datetime.utcnow().isoformat()

    return jsonify({'message': 'Soft skills answers submitted successfully'})