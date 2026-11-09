from flask import Blueprint, jsonify, request
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from controllers.interview_controller import interview_controller
import logging

bp = Blueprint("interview_service", __name__, url_prefix="/api/interview")

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@bp.route("/start", methods=["POST"])
def start_interview():
    """
    Start a new interview session
    Request body: {user_id, role, track}
    """
    try:
        data = request.get_json(force=True, silent=True) or {}

        user_id = data.get("user_id")
        role = data.get("role", "general")
        track = data.get("track", "technical")

        if not user_id:
            return jsonify({"error": "user_id is required"}), 400

        result = interview_controller.start_interview(user_id, role, track)
        return jsonify(result), 200
    except Exception as e:
        logger.error(f"Error in start_interview: {e}")
        return jsonify({"error": str(e)}), 500

@bp.route("/question/<session_id>", methods=["GET"])
def get_question(session_id):
    """
    Get a question for the current round
    Query params: round (optional)
    """
    try:
        round_num = request.args.get("round", type=int)

        if round_num is not None:
            question = interview_controller.get_question(session_id, round_num)
        else:
            question = interview_controller.get_question(session_id)
        return jsonify(question), 200
    except ValueError as e:
        return jsonify({"error": str(e)}), 404
    except Exception as e:
        logger.error(f"Error in get_question: {e}")
        return jsonify({"error": str(e)}), 500

@bp.route("/submit", methods=["POST"])
def submit_answer():
    """
    Submit an answer for a question
    Request body: {session_id, question_id, answer, metadata}
    """
    try:
        data = request.get_json(force=True, silent=True) or {}

        session_id = data.get("session_id")
        question_id = data.get("question_id")
        answer = data.get("answer")
        metadata = data.get("metadata", {})

        if not session_id or not question_id or answer is None:
            return jsonify({"error": "session_id, question_id, and answer are required"}), 400

        result = interview_controller.submit_answer(session_id, question_id, answer, metadata)
        return jsonify(result), 200
    except Exception as e:
        logger.error(f"Error in submit_answer: {e}")
        return jsonify({"error": str(e)}), 500

@bp.route("/evaluate/<session_id>/<int:round_num>", methods=["POST"])
def evaluate_round(session_id, round_num):
    """
    Evaluate answers for a specific round
    """
    try:
        result = interview_controller.evaluate_round(session_id, round_num)
        return jsonify(result), 200
    except ValueError as e:
        return jsonify({"error": str(e)}), 404
    except Exception as e:
        logger.error(f"Error in evaluate_round: {e}")
        return jsonify({"error": str(e)}), 500

@bp.route("/results/<session_id>", methods=["GET"])
def get_results(session_id):
    """
    Get final interview results
    """
    try:
        results = interview_controller.get_results(session_id)
        return jsonify(results), 200
    except ValueError as e:
        return jsonify({"error": str(e)}), 404
    except Exception as e:
        logger.error(f"Error in get_results: {e}")
        return jsonify({"error": str(e)}), 500

@bp.route("/session/<session_id>", methods=["GET"])
def get_session(session_id):
    """
    Get session information
    """
    try:
        # This would be implemented to return session details
        return jsonify({"message": "Session endpoint not fully implemented"}), 200
    except Exception as e:
        logger.error(f"Error in get_session: {e}")
        return jsonify({"error": str(e)}), 500