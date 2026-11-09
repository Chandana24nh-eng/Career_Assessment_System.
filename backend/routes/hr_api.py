from flask import Blueprint, request, jsonify
from controllers.interview_controller import interview_controller
from ml.hr_answer_scorer import hr_scorer
from services.evaluation_service import evaluation_service
import os

# Get the project root directory (two levels up from routes)
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

bp = Blueprint('hr', __name__, url_prefix='/api/hr')

@bp.route('/submit-answer', methods=['POST'])
def submit_hr_answer():
    """Submit an HR round answer with text and optional audio"""
    data = request.get_json()

    session_id = data.get('sessionId')
    question_id = data.get('questionId')
    answer_text = data.get('answerText')
    word_count = data.get('wordCount', 0)
    time_taken = data.get('timeTaken', 0)
    audio_url = data.get('audioUrl')
    audio_duration = data.get('audioDuration')

    if not session_id or not question_id or not answer_text:
        return jsonify({'error': 'sessionId, questionId, and answerText are required'}), 400

    try:
        # Submit the answer to the controller first
        result = interview_controller.submit_hr_answer(
            session_id=session_id,
            question_id=question_id,
            answer_text=answer_text,
            word_count=word_count,
            time_taken=time_taken,
            audio_url=audio_url,
            audio_duration=audio_duration
        )

        # Score the HR answer using our new evaluation system separately
        evaluation_result = evaluation_service.evaluate_hr_answer(
            question_id=question_id,
            answer_text=answer_text
        )

        # Add the evaluation result to the response
        result['evaluation'] = evaluation_result

        return jsonify(result)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@bp.route('/submit-voice-answer', methods=['POST'])
def submit_voice_hr_answer():
    """Submit a voice HR answer with audio and optional transcript for NLP analysis"""
    data = request.get_json()

    session_id = data.get('sessionId')
    question_id = data.get('questionId')
    audio_data = data.get('audioData')  # Base64 encoded audio data
    text_transcript = data.get('textTranscript', '')
    word_count = data.get('wordCount', 0)
    time_taken = data.get('timeTaken', 0)
    pause_count = data.get('pauseCount', 0)
    speech_rate = data.get('speechRate', None)
    clarity_score = data.get('clarityScore', 0.5)
    confidence_score = data.get('confidenceScore', 0.5)

    if not session_id or not question_id:
        return jsonify({'error': 'sessionId and questionId are required'}), 400

    if not text_transcript:
        return jsonify({'error': 'textTranscript is required'}), 400

    try:
        # Prepare answer data with voice metrics
        answer_data = {
            'transcript': text_transcript,
            'text': text_transcript,
            'clarity_score': clarity_score,
            'confidence_score': confidence_score,
            'pause_count': pause_count,
            'speech_rate': speech_rate
        }

        # Use the evaluation service for voice HR evaluation
        evaluation_result = evaluation_service.evaluate_voice_hr_answer(
            question_id=question_id,
            answer_data=answer_data
        )

        # Submit the answer to the controller
        result = interview_controller.submit_hr_answer(
            session_id=session_id,
            question_id=question_id,
            answer_text=text_transcript or 'Voice response',
            word_count=word_count,
            time_taken=time_taken
        )

        # Add the voice evaluation result to the response
        result['voice_evaluation'] = evaluation_result

        return jsonify(result)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@bp.route('/get-question', methods=['GET'])
def get_hr_question():
    """Get an HR question for the current session"""
    session_id = request.args.get('sessionId')
    round_num = request.args.get('round', type=int)

    if not session_id:
        return jsonify({'error': 'sessionId is required'}), 400

    try:
        question = interview_controller.get_question(session_id, round_num)

        if 'message' in question and 'No questions available' in question['message']:
            return jsonify({'error': question['message']}), 404

        return jsonify(question)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@bp.route('/evaluate-answer', methods=['POST'])
def evaluate_hr_answer():
    """Evaluate an HR answer using our rule-based system"""
    data = request.get_json()

    question_id = data.get('questionId')
    answer_text = data.get('answerText')
    question_category = data.get('category')  # Optional category for specialized evaluation

    if not question_id or not answer_text:
        return jsonify({'error': 'questionId and answerText are required'}), 400

    try:
        # Use the new HR evaluation system
        evaluation_result = evaluation_service.evaluate_hr_answer(
            question_id=question_id,
            answer_text=answer_text,
            question_category=question_category
        )
        return jsonify(evaluation_result)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@bp.route('/evaluate-voice-answer', methods=['POST'])
def evaluate_voice_hr_answer():
    """Evaluate a voice HR answer using advanced NLP techniques"""
    data = request.get_json()

    question_id = data.get('questionId')
    text_transcript = data.get('textTranscript', '')
    question_text = data.get('questionText', '')
    pause_count = data.get('pauseCount', 0)
    speech_rate = data.get('speechRate', None)
    clarity_score = data.get('clarityScore', 0.5)
    confidence_score = data.get('confidenceScore', 0.5)

    if not question_id:
        return jsonify({'error': 'questionId is required'}), 400

    if not text_transcript:
        return jsonify({'error': 'textTranscript is required'}), 400

    try:
        # Prepare answer data with voice metrics
        answer_data = {
            'transcript': text_transcript,
            'text': text_transcript,
            'clarity_score': clarity_score,
            'confidence_score': confidence_score,
            'pause_count': pause_count,
            'speech_rate': speech_rate
        }

        # Use the evaluation service for voice HR evaluation
        evaluation_result = evaluation_service.evaluate_voice_hr_answer(
            question_id=question_id,
            answer_data=answer_data
        )

        return jsonify(evaluation_result)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@bp.route('/get-structured-questions', methods=['GET'])
def get_structured_hr_questions():
    """Get HR questions organized by category for structured interview"""
    try:
        # Load HR questions from the data file
        import json

        hr_questions_file = os.path.join(PROJECT_ROOT, "data", "questions", "hr_round.json")

        if not os.path.exists(hr_questions_file):
            return jsonify({'error': 'HR questions file not found at: ' + hr_questions_file}), 404

        with open(hr_questions_file, 'r', encoding='utf-8') as f:
            data = json.load(f)

        questions = data.get('questions', [])

        # Organize questions by category
        categorized_questions = {}
        for question in questions:
            category = question.get('category', 'General')
            if category not in categorized_questions:
                categorized_questions[category] = []
            categorized_questions[category].append(question)

        # Define the required categories in order
        required_categories = [
            "Introduction & Communication",
            "Motivation & Career Clarity",
            "Strengths & Weaknesses",
            "Behavior & Ethics",
            "Company & Role Fit"
        ]

        # Structure the response with required categories
        structured_questions = {}
        for category in required_categories:
            structured_questions[category] = categorized_questions.get(category, [])

        # Add any additional categories that might exist
        for category, questions_list in categorized_questions.items():
            if category not in required_categories:
                structured_questions[category] = questions_list

        return jsonify({
            "total_questions": len(questions),
            "categories": required_categories,
            "structured_questions": structured_questions
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@bp.route('/get-evaluation-criteria', methods=['GET'])
def get_evaluation_criteria():
    """Get the HR evaluation criteria and weights"""
    criteria = {
        "categories": {
            "Communication": {
                "weight": "High",
                "description": "Can this person speak clearly without nonsense?",
                "evaluation_points": [
                    "Clear communication",
                    "Relevant experience",
                    "No rambling",
                    "Natural delivery"
                ]
            },
            "Attitude": {
                "weight": "Very High",
                "description": "Are they serious or just desperate?",
                "evaluation_points": [
                    "Positive attitude",
                    "Career motivation",
                    "Growth mindset",
                    "Enthusiasm"
                ]
            },
            "Honesty": {
                "weight": "Very High",
                "description": "Self-awareness and authenticity check",
                "evaluation_points": [
                    "Realistic self-assessment",
                    "No fake weaknesses",
                    "Genuine improvement efforts",
                    "Authentic responses"
                ]
            },
            "Confidence": {
                "weight": "High",
                "description": "Confidence without arrogance",
                "evaluation_points": [
                    "Self-assurance",
                    "Balanced responses",
                    "Professional demeanor",
                    "No arrogance"
                ]
            },
            "Cultural Fit": {
                "weight": "Medium",
                "description": "Alignment with company values",
                "evaluation_points": [
                    "Teamwork orientation",
                    "Company research",
                    "Value alignment",
                    "Collaboration skills"
                ]
            }
        },
        "scoring_guide": {
            "PASS": "Score 7-10: Clear, honest, motivated",
            "HOLD": "Score 4-6: Good skills, weak attitude",
            "REJECT": "Score 0-3: Excuses, fake answers, no clarity"
        },
        "interview_structure": {
            "duration": "20-30 minutes",
            "total_questions": "8-10 questions",
            "categories_distribution": {
                "Introduction & Communication": 2,
                "Motivation & Career Clarity": 2,
                "Strengths & Weaknesses": 2,
                "Behavior & Ethics": 2-3,
                "Company & Role Fit": 1
            }
        }
    }

    return jsonify(criteria)