from flask import Blueprint, jsonify, request
import requests
import json
import os

bp = Blueprint('career_coach', __name__, url_prefix='/api/career-coach')

# Configuration for the ML service
ML_SERVICE_URL = "http://localhost:5006"

@bp.route('/analyze-job-role', methods=['POST'])
def analyze_job_role():
    """Analyze a job role and return required skills"""
    try:
        data = request.get_json()
        job_role = data.get('job_role')

        if not job_role:
            return jsonify({"error": "job_role is required"}), 400

        # Forward the request to the ML service
        ml_response = requests.post(
            f"{ML_SERVICE_URL}/analyze_job_role",
            json={"job_role": job_role},
            timeout=30
        )

        if ml_response.status_code != 200:
            return jsonify({"error": "Failed to analyze job role"}), 500

        return jsonify(ml_response.json())

    except requests.exceptions.RequestException as e:
        return jsonify({"error": f"Connection error: {str(e)}"}), 500
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@bp.route('/analyze-skills', methods=['POST'])
def analyze_skills():
    """Analyze skills and find related job roles"""
    try:
        data = request.get_json()
        skills = data.get('skills')

        if not skills:
            return jsonify({"error": "skills is required"}), 400

        # Forward the request to the ML service
        ml_response = requests.post(
            f"{ML_SERVICE_URL}/analyze_skills",
            json={"skills": skills},
            timeout=30
        )

        if ml_response.status_code != 200:
            return jsonify({"error": "Failed to analyze skills"}), 500

        return jsonify(ml_response.json())

    except requests.exceptions.RequestException as e:
        return jsonify({"error": f"Connection error: {str(e)}"}), 500
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@bp.route('/analyze-resume', methods=['POST'])
def analyze_resume():
    """Analyze a resume and extract skills/jobs"""
    try:
        data = request.get_json()
        resume_text = data.get('resume_text')

        if not resume_text:
            return jsonify({"error": "resume_text is required"}), 400

        # Forward the request to the ML service
        ml_response = requests.post(
            f"{ML_SERVICE_URL}/analyze_resume",
            json={"resume_text": resume_text},
            timeout=30
        )

        if ml_response.status_code != 200:
            return jsonify({"error": "Failed to analyze resume"}), 500

        return jsonify(ml_response.json())

    except requests.exceptions.RequestException as e:
        return jsonify({"error": f"Connection error: {str(e)}"}), 500
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@bp.route('/chat', methods=['POST'])
def chat():
    """Chat with the career coach"""
    try:
        data = request.get_json()
        message = data.get('message')
        session_id = data.get('session_id')
        context = data.get('context', {})

        if not message:
            return jsonify({"error": "message is required"}), 400

        # Forward the request to the ML service
        ml_response = requests.post(
            f"{ML_SERVICE_URL}/chat",
            json={"message": message, "session_id": session_id, "context": context},
            timeout=30
        )

        if ml_response.status_code != 200:
            return jsonify({"error": "Failed to get chat response"}), 500

        return jsonify(ml_response.json())

    except requests.exceptions.RequestException as e:
        return jsonify({"error": f"Connection error: {str(e)}"}), 500
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@bp.route('/health', methods=['GET'])
def health():
    """Health check for the career coach API"""
    try:
        response = requests.get(f"{ML_SERVICE_URL}/health", timeout=10)
        if response.status_code == 200:
            return jsonify({"status": "healthy", "ml_service_status": "reachable"})
        else:
            return jsonify({"status": "unhealthy", "ml_service_status": "unreachable"})
    except:
        return jsonify({"status": "unhealthy", "ml_service_status": "unreachable"})