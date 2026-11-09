from flask import Blueprint, jsonify, request
import json
import os
import uuid
from datetime import datetime
from ml.voice_analysis import voice_analysis

bp = Blueprint('voice_assessment', __name__, url_prefix='/api/voice')

@bp.route('/analyze', methods=['POST'])
def analyze_voice():
    """
    Analyze voice input for assessment
    Request body: {audio_data, question_id, session_id}
    """
    try:
        data = request.get_json(force=True, silent=True) or {}

        audio_data = data.get('audio_data')
        question_id = data.get('question_id')
        session_id = data.get('session_id')

        if not audio_data:
            return jsonify({'error': 'audio_data is required'}), 400

        # Perform voice analysis using the ML module
        analysis_result = voice_analysis.analyze_tone(audio_data)
        pronunciation_result = voice_analysis.assess_pronunciation(audio_data)
        fluency_result = voice_analysis.evaluate_fluency(audio_data)

        # Combine all results
        combined_result = {
            'question_id': question_id,
            'session_id': session_id,
            'timestamp': datetime.now().isoformat(),
            'tone_analysis': analysis_result,
            'pronunciation_analysis': pronunciation_result,
            'fluency_analysis': fluency_result,
            'overall_score': round((
                analysis_result['confidence_score'] +
                pronunciation_result['pronunciation_score'] +
                fluency_result['fluency_score']
            ) / 3, 2)
        }

        return jsonify(combined_result), 200

    except Exception as e:
        return jsonify({'error': str(e)}), 500

@bp.route('/evaluate-answer', methods=['POST'])
def evaluate_voice_answer():
    """
    Evaluate a voice answer combining voice analysis with content analysis
    Request body: {audio_data, text_transcript, question_id, ideal_answer}
    """
    try:
        data = request.get_json(force=True, silent=True) or {}

        audio_data = data.get('audio_data')
        text_transcript = data.get('text_transcript')
        question_id = data.get('question_id')
        ideal_answer = data.get('ideal_answer', '')
        question_text = data.get('question_text', '')
        pause_count = data.get('pause_count', 0)
        speech_rate = data.get('speech_rate', None)
        clarity_score = data.get('clarity_score', 0.7)
        confidence_score = data.get('confidence_score', 0.7)

        # If we have text transcript, we can use the evaluation service
        if text_transcript:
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
            from services.evaluation_service import evaluation_service
            question_id = question_id or 'voice-question-default'  # Provide default if None
            evaluation_result = evaluation_service.evaluate_voice_hr_answer(
                question_id=question_id,
                answer_data=answer_data
            )

            # Convert the evaluation service result to the expected format
            # The evaluation service returns a different format than analyze_voice_hr_answer
            formatted_result = {
                'question_id': question_id,
                'voice_analysis': {
                    'tone': 'neutral',  # Placeholder - would come from actual voice analysis
                    'confidence_score': confidence_score,  # Would come from actual analysis
                    'pronunciation_score': clarity_score,  # Would come from actual analysis
                    'fluency_score': 0.8,  # Would come from actual analysis
                    'clarity': 'good'  # Placeholder
                },
                'content_analysis': {
                    'relevance_score': 0.7,  # Would come from actual analysis
                    'keywords_matched': []  # Would come from actual analysis
                },
                'overall_score': evaluation_result.get('score', 0),
                'feedback': evaluation_result.get('feedback', ''),
                'strengths': evaluation_result.get('breakdown', {}).get('communication', 0) > 0 and ['Communication'] or [''],
                'improvementAreas': evaluation_result.get('breakdown', {}).get('communication', 0) == 0 and ['Communication clarity'] or []
            }

            # Add strengths and improvement areas from the evaluation result
            breakdown = evaluation_result.get('breakdown', {})
            strengths = []
            improvement_areas = []

            # Map breakdown to strengths/improvement areas
            if breakdown.get('communication', 0) > 0:
                strengths.append("Communication")
            else:
                improvement_areas.append("Communication clarity")

            if breakdown.get('confidence', 0) > 0:
                strengths.append("Confidence")
            else:
                improvement_areas.append("Confidence indicators")

            if breakdown.get('attitude', 0) > 0:
                strengths.append("Positive attitude")
            else:
                improvement_areas.append("Positive attitude")

            if breakdown.get('honesty', 0) > 0:
                strengths.append("Honesty")
            else:
                improvement_areas.append("Honesty indicators")

            # Add voice-specific strengths
            if breakdown.get('voice_confidence', 0.5) > 0.7:
                strengths.append("Voice confidence")
            else:
                improvement_areas.append("Voice confidence")

            if breakdown.get('voice_clarity', 0.5) > 0.7:
                strengths.append("Voice clarity")
            else:
                improvement_areas.append("Voice clarity")

            if breakdown.get('pause_count', 0) <= 2:
                strengths.append("Good fluency")
            else:
                improvement_areas.append("Speaking fluency")

            formatted_result['strengths'] = [s for s in strengths if s]  # Remove empty strings
            formatted_result['improvementAreas'] = [ia for ia in improvement_areas if ia]  # Remove empty strings

            # If no strengths were found, add a default
            if not formatted_result['strengths']:
                formatted_result['strengths'] = ["Good attempt"]

            # If no improvement areas were found, add a default
            if not formatted_result['improvementAreas']:
                formatted_result['improvementAreas'] = ["Consider providing more detailed examples with better structure"]

        else:
            # Fallback to original method if no text transcript
            if not audio_data:
                return jsonify({'error': 'audio_data or text_transcript is required'}), 400

            # Perform voice analysis
            voice_result = voice_analysis.analyze_tone(audio_data)
            pronunciation_result = voice_analysis.assess_pronunciation(audio_data)
            fluency_result = voice_analysis.evaluate_fluency(audio_data)

            # For content analysis, we would normally use NLP services
            # For now, we'll simulate content analysis
            content_score = simulate_content_analysis(text_transcript, ideal_answer)

            # Combine all scores
            overall_score = round((
                voice_result['confidence_score'] * 0.3 +
                pronunciation_result['pronunciation_score'] * 0.2 +
                fluency_result['fluency_score'] * 0.2 +
                content_score * 0.3
            ) * 100, 2)

            formatted_result = {
                'question_id': question_id,
                'voice_analysis': {
                    'tone': voice_result['tone'],
                    'confidence_score': voice_result['confidence_score'],
                    'pronunciation_score': pronunciation_result['pronunciation_score'],
                    'fluency_score': fluency_result['fluency_score'],
                    'clarity': pronunciation_result['clarity']
                },
                'content_analysis': {
                    'relevance_score': content_score,
                    'keywords_matched': extract_keywords(text_transcript, ideal_answer)
                },
                'overall_score': overall_score,
                'feedback': generate_voice_feedback(voice_result, pronunciation_result, fluency_result, content_score)
            }

        return jsonify(formatted_result), 200

    except Exception as e:
        return jsonify({'error': str(e)}), 500

def simulate_content_analysis(transcript, ideal_answer):
    """Simulate content analysis for voice answer"""
    if not transcript or not ideal_answer:
        return 0.5  # Default score if no data available

    # Simple keyword matching simulation
    transcript_lower = transcript.lower()
    ideal_lower = ideal_answer.lower()

    # Count matching words
    transcript_words = set(transcript_lower.split())
    ideal_words = set(ideal_lower.split())

    matches = len(transcript_words.intersection(ideal_words))
    total_ideal = len(ideal_words)

    if total_ideal == 0:
        return 0.5  # Default if no ideal answer words

    # Calculate relevance score based on keyword matches
    relevance_score = min(1.0, matches / total_ideal if total_ideal > 0 else 0)
    return relevance_score

def extract_keywords(transcript, ideal_answer):
    """Extract matching keywords between transcript and ideal answer"""
    transcript_lower = transcript.lower()
    ideal_lower = ideal_answer.lower()

    transcript_words = set(transcript_lower.split())
    ideal_words = set(ideal_lower.split())

    return list(transcript_words.intersection(ideal_words))

def generate_voice_feedback(tone_result, pronunciation_result, fluency_result, content_score):
    """Generate feedback based on voice analysis results"""
    feedback_parts = []

    # Tone feedback
    if tone_result['confidence_score'] >= 0.8:
        feedback_parts.append("Your confident tone demonstrates good self-assurance.")
    elif tone_result['confidence_score'] >= 0.6:
        feedback_parts.append("Your tone is generally confident with room for improvement.")
    else:
        feedback_parts.append("Work on projecting more confidence in your voice.")

    # Pronunciation feedback
    if pronunciation_result['pronunciation_score'] >= 0.9:
        feedback_parts.append("Excellent pronunciation and clarity.")
    elif pronunciation_result['pronunciation_score'] >= 0.7:
        feedback_parts.append("Good pronunciation with minor improvements possible.")
    else:
        feedback_parts.append("Focus on clearer pronunciation and articulation.")

    # Fluency feedback
    if fluency_result['fluency_score'] >= 0.9:
        feedback_parts.append("Your speech flows smoothly with good pacing.")
    elif fluency_result['fluency_score'] >= 0.7:
        feedback_parts.append("Generally fluent with minor hesitations.")
    else:
        feedback_parts.append("Work on maintaining steady speech flow and reducing pauses.")

    # Content feedback
    if content_score >= 0.8:
        feedback_parts.append("Your answer covers the key points effectively.")
    elif content_score >= 0.6:
        feedback_parts.append("Your answer covers most key points with some room for improvement.")
    else:
        feedback_parts.append("Try to address more of the key points in your response.")

    return " ".join(feedback_parts)

@bp.route('/hr-evaluate', methods=['POST'])
def evaluate_hr_voice_answer():
    """
    Specialized endpoint for evaluating HR voice answers with advanced NLP analysis
    Request body: {text_transcript, question_text, pause_count, clarity_score, confidence_score}
    """
    try:
        data = request.get_json(force=True, silent=True) or {}

        text_transcript = data.get('text_transcript')
        question_text = data.get('question_text', '')
        pause_count = data.get('pause_count', 0)
        speech_rate = data.get('speech_rate', None)
        clarity_score = data.get('clarity_score', 0.7)
        confidence_score = data.get('confidence_score', 0.7)
        question_category = data.get('question_category', 'General')

        if not text_transcript:
            return jsonify({'error': 'text_transcript is required'}), 400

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
        from services.evaluation_service import evaluation_service
        evaluation_result = evaluation_service.evaluate_voice_hr_answer(
            question_id='voice-hr-question',  # Placeholder ID
            answer_data=answer_data
        )

        # Enhance the result with HR-specific feedback based on question category
        enhanced_feedback = evaluation_result.get('feedback', '')
        if question_category:
            category_specific_feedback = get_hr_category_feedback(question_category, evaluation_result)
            if category_specific_feedback:
                enhanced_feedback += " " + category_specific_feedback

        result = {
            'voice_hr_analysis': evaluation_result,
            'question_category': question_category,
            'enhanced_feedback': enhanced_feedback,
            'overall_score': evaluation_result.get('score', 0)
        }

        return jsonify(result), 200

    except Exception as e:
        return jsonify({'error': str(e)}), 500

def get_hr_category_feedback(category, analysis_result):
    """Generate category-specific feedback for HR questions"""
    feedback_map = {
        "Introduction & Communication": "Focus on clear communication and engaging introduction techniques.",
        "Motivation & Career Clarity": "Ensure your motivation aligns with the role and company goals.",
        "Strengths & Weaknesses": "Be honest about strengths and show self-awareness about weaknesses with improvement plans.",
        "Behavior & Ethics": "Demonstrate ethical behavior and professional integrity in your examples.",
        "Company & Role Fit": "Show research about the company and explain how you fit the role requirements."
    }
    return feedback_map.get(category, "")