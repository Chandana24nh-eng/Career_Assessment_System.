from flask import Blueprint, request, jsonify
from ml.hr_answer_scorer import hr_scorer
from ml.job_recommendation_model import job_recommender
from ml.resume_parser import resume_parser
import os

bp = Blueprint('ml_services', __name__, url_prefix='/api/ml')

@bp.route('/hr-score', methods=['POST'])
def score_hr_answer():
    """Score an HR answer using ML model"""
    try:
        data = request.get_json()
        answer_text = data.get('answerText', '')

        if not answer_text:
            return jsonify({'error': 'answerText is required'}), 400

        # Predict score using ML model
        score, label = hr_scorer.predict_score(answer_text)

        return jsonify({
            'score': score,
            'label': label,
            'answerText': answer_text
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@bp.route('/job-recommend', methods=['POST'])
def recommend_job():
    """Recommend job roles based on skills and scores"""
    try:
        data = request.get_json()
        skills = data.get('skills', [])
        technical_score = data.get('technicalScore', 0)
        hr_score = data.get('hrScore', 0)

        if not skills:
            return jsonify({'error': 'skills are required'}), 400

        # Predict job role using ML model
        job_role = job_recommender.predict_job_role(skills, technical_score, hr_score)
        top_jobs = job_recommender.predict_top_jobs(skills, technical_score, hr_score, top_n=3)

        return jsonify({
            'recommendedJob': job_role,
            'topJobs': top_jobs,
            'skills': skills,
            'technicalScore': technical_score,
            'hrScore': hr_score
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@bp.route('/parse-resume', methods=['POST'])
def parse_resume():
    """Parse resume and extract skills and experience"""
    try:
        if 'resume' not in request.files:
            return jsonify({'error': 'resume file is required'}), 400

        file = request.files['resume']
        filename = file.filename

        if not filename or not (filename.lower().endswith(('.pdf', '.docx'))):
            return jsonify({'error': 'Invalid file type. Please upload PDF or DOCX.'}), 400

        # Save file temporarily
        temp_path = os.path.join('temp', filename)
        os.makedirs('temp', exist_ok=True)
        file.save(temp_path)

        # Parse resume
        result = resume_parser.parse_resume(temp_path)

        # Clean up temp file
        os.remove(temp_path)

        return jsonify(result)
    except Exception as e:
        # Clean up temp file if error occurs
        if 'temp_path' in locals() and os.path.exists(temp_path):
            os.remove(temp_path)
        return jsonify({'error': str(e)}), 500

@bp.route('/train-models', methods=['POST'])
def train_models():
    """Train ML models with new data"""
    try:
        data = request.get_json()
        model_type = data.get('modelType', '')

        if model_type == 'hr-scorer':
            hr_scorer.train_model()
            return jsonify({'message': 'HR scorer model trained successfully'})
        elif model_type == 'job-recommender':
            job_recommender.train_model()
            return jsonify({'message': 'Job recommendation model trained successfully'})
        else:
            return jsonify({'error': 'Invalid model type. Use "hr-scorer" or "job-recommender"'}), 400
    except Exception as e:
        return jsonify({'error': str(e)}), 500