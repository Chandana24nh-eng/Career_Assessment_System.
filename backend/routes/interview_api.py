from flask import Blueprint, request, jsonify
from datetime import datetime
import json
import os
from ml.hr_answer_scorer import hr_scorer

bp = Blueprint('interview', __name__, url_prefix='/api/interview')

# In-memory storage for interview data (in production, use a database)
interviews = {}

@bp.route('/submit', methods=['POST'])
def submit_interview():
    """Submit user answers for an interview session"""
    data = request.get_json()
    interview_id = data.get('interviewId')
    answers = data.get('answers')
    time_tracking = data.get('timeTracking')
    round_number = data.get('roundNumber')

    if not interview_id or not answers:
        return jsonify({'error': 'interviewId and answers are required'}), 400

    # Initialize interview if not exists
    if interview_id not in interviews:
        interviews[interview_id] = {
            'rounds': {},
            'startedAt': datetime.utcnow().isoformat()
        }

    # Process answers and potentially score HR answers with ML
    processed_answers = {}
    for question_id, answer in answers.items():
        # If the answer is a text answer (HR/scenario), score it with ML
        if isinstance(answer, str) and len(answer.split()) > 5:  # Likely a text answer
            # Score with ML model
            try:
                score, label = hr_scorer.predict_score(answer)
                processed_answers[question_id] = {
                    'text': answer,
                    'ml_score': score,
                    'ml_label': label
                }
            except Exception as e:
                # If ML scoring fails, store the answer as is
                processed_answers[question_id] = answer
        else:
            processed_answers[question_id] = answer

    # Store the round data
    interviews[interview_id]['rounds'][round_number] = {
        'answers': processed_answers,
        'timeTracking': time_tracking,
        'submittedAt': datetime.utcnow().isoformat()
    }

    return jsonify({
        'message': 'Interview round submitted successfully',
        'interviewId': interview_id,
        'round': round_number
    })

@bp.route('/submit-final', methods=['POST'])
def submit_final_interview():
    """Submit final interview and calculate results"""
    data = request.get_json()
    interview_id = data.get('interviewId')

    if not interview_id:
        return jsonify({'error': 'interviewId is required'}), 400

    if interview_id not in interviews:
        return jsonify({'error': 'Interview not found'}), 404

    # Calculate scores
    interview_data = interviews[interview_id]
    scores = calculate_interview_scores(interview_data)

    # Store final results
    interviews[interview_id]['results'] = scores
    interviews[interview_id]['completedAt'] = datetime.utcnow().isoformat()

    return jsonify({
        'message': 'Final interview submitted successfully',
        'interviewId': interview_id,
        'scores': scores
    })

@bp.route('/results/<interview_id>', methods=['GET'])
def get_interview_results(interview_id):
    """Get interview results"""
    if interview_id not in interviews:
        return jsonify({'error': 'Interview not found'}), 404

    interview_data = interviews[interview_id]

    # If results don't exist yet, calculate them
    if 'results' not in interview_data:
        scores = calculate_interview_scores(interview_data)
        interviews[interview_id]['results'] = scores

    return jsonify({
        'interviewId': interview_id,
        'results': interviews[interview_id]['results'],
        'completedAt': interviews[interview_id].get('completedAt')
    })

def calculate_interview_scores(interview_data):
    """Calculate scores based on interview answers and timing"""
    total_mcq_score = 0
    mcq_count = 0
    total_coding_score = 0
    coding_count = 0
    total_text_score = 0
    text_count = 0
    total_voice_score = 0
    voice_count = 0

    # Process each round
    for round_num, round_data in interview_data['rounds'].items():
        answers = round_data.get('answers', {})

        for question_id, answer in answers.items():
            # Determine question type and score accordingly
            if isinstance(answer, dict) and 'ml_score' in answer:
                # This is an HR answer that was scored by ML
                ml_score = answer['ml_score']
                total_text_score += ml_score * 10  # Convert 0-10 ML score to 0-100
                text_count += 1
            elif isinstance(answer, dict) and 'voice_analysis' in answer:
                # This is a voice HR answer with voice analysis
                voice_analysis = answer['voice_analysis']
                # Calculate score based on voice analysis components
                voice_score = (voice_analysis.get('confidence_score', 0.5) * 100 * 0.3 +
                              voice_analysis.get('pronunciation_score', 0.5) * 100 * 0.3 +
                              voice_analysis.get('fluency_score', 0.5) * 100 * 0.4)
                total_voice_score += voice_score
                voice_count += 1
            elif isinstance(answer, str) and len(answer) > 0:
                # For text answers not processed by ML, use word count and basic scoring
                words = len(answer.split())
                if words >= 150 and words <= 250:  # Proper length
                    # Base score based on content quality (simplified)
                    base_score = 65
                    if words > 200:  # More detailed answers
                        base_score += 10
                    total_text_score += base_score
                    text_count += 1
                elif words > 0:  # Answer but not enough words
                    total_text_score += 40  # Lower score
                    text_count += 1
            elif isinstance(answer, dict) and 'code' in answer:
                # For coding answers, we'd typically run tests
                # For now, we'll score based on code length and structure
                code = answer['code']
                if len(code.strip()) > 20:  # At least some code written
                    total_coding_score += 70  # Base score for coding
                    coding_count += 1
                else:
                    total_coding_score += 30  # Low score for minimal code
                    coding_count += 1
            elif isinstance(answer, str) and answer.strip() != '':
                # For MCQ answers, we'd check against correct answers
                # For now, we'll just count as answered
                total_mcq_score += 60  # Base score for MCQ
                mcq_count += 1

    # Calculate averages
    technical_score = 0
    if mcq_count > 0:
        technical_score = (total_mcq_score / mcq_count)

    hr_score = 0
    if text_count > 0:
        # Convert ML scores from 0-10 range to 0-100 range
        hr_score = (total_text_score / text_count) if text_count > 0 else 0

    voice_score = 0
    if voice_count > 0:
        voice_score = (total_voice_score / voice_count) if voice_count > 0 else 0

    # Combine HR and voice scores
    combined_hr_score = hr_score
    if voice_count > 0:
        # If we have voice scores, combine them with text scores
        combined_hr_score = (hr_score + voice_score) / 2

    # Coding status based on coding score
    coding_status = 'Fail'
    if coding_count > 0:
        avg_coding_score = total_coding_score / coding_count
        coding_status = 'Pass' if avg_coding_score >= 70 else 'Fail'
    else:
        coding_status = 'Not Attempted'  # If no coding questions were asked

    # Final verdict based on scores
    final_verdict = 'Not Ready'
    if technical_score >= 70 and combined_hr_score >= 70:
        if coding_status == 'Pass' or coding_status == 'Not Attempted':
            final_verdict = 'Suitable'
        else:
            final_verdict = 'Needs Improvement'
    elif technical_score >= 60 and combined_hr_score >= 60:
        final_verdict = 'Needs Improvement'
    else:
        final_verdict = 'Not Ready'

    return {
        'technicalScore': round(technical_score, 2),
        'hrScore': round(combined_hr_score, 2),
        'voiceScore': round(voice_score, 2),
        'codingStatus': coding_status,
        'finalVerdict': final_verdict,
        'feedback': generate_feedback(technical_score, combined_hr_score, coding_status, final_verdict)
    }

def generate_feedback(technical_score, hr_score, coding_status, final_verdict):
    """Generate feedback based on scores"""
    feedback_parts = []

    if technical_score >= 80:
        feedback_parts.append("Strong technical skills demonstrated.")
    elif technical_score >= 60:
        feedback_parts.append("Good technical skills with room for improvement.")
    else:
        feedback_parts.append("Technical skills need significant improvement.")

    if hr_score >= 80:
        feedback_parts.append("Excellent communication and interpersonal skills.")
    elif hr_score >= 60:
        feedback_parts.append("Good communication skills with some areas to improve.")
    else:
        feedback_parts.append("Communication skills need improvement.")

    if coding_status == 'Pass':
        feedback_parts.append("Coding challenges completed successfully.")
    elif coding_status == 'Fail':
        feedback_parts.append("Coding challenges need more practice.")

    if final_verdict == 'Suitable':
        feedback_parts.append("Overall suitable for the position.")
    elif final_verdict == 'Needs Improvement':
        feedback_parts.append("Suitable with some areas needing improvement.")
    else:
        feedback_parts.append("Not suitable for the position at this time.")

    return " ".join(feedback_parts)