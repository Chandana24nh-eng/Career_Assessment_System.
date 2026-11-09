from flask import Blueprint, jsonify, request
from datetime import datetime
import random
import json
import os

bp = Blueprint('analysis', __name__, url_prefix='/api/analyzeResults')

# In-memory storage for assessments (in production, use a database)
assessments = {}

def calculate_mcq_score(answers):
    """Calculate score for multiple choice questions"""
    if not answers:
        return 0

    correct_answers = 0
    total_questions = len(answers)

    # For demo purposes, we'll assume 70% of answers are correct
    # In a real implementation, we would compare with actual correct answers
    correct_answers = int(total_questions * 0.7)

    return round((correct_answers / total_questions) * 100, 2)

def calculate_coding_score(solutions):
    """Calculate score for coding tasks"""
    if not solutions:
        return 0

    # For demo purposes, we'll generate a random score
    # In a real implementation, we would run tests against the solutions
    return random.randint(70, 95)

def calculate_communication_score(soft_skills_answers):
    """Calculate score for soft skills questions"""
    if not soft_skills_answers:
        return 0

    # For demo purposes, we'll generate a random score
    # In a real implementation, we would use NLP analysis
    return random.randint(60, 90)

def calculate_results(assessment_id, submitted_data=None):
    """Calculate assessment results"""
    # In-memory storage for assessments (in production, use a database)
    from .questions_api import assessments as questions_assessments

    # Check if assessment exists in questions API storage
    assessment_data = questions_assessments.get(assessment_id)

    # Get assessment type
    assessment_type = assessment_data.get("assessmentType", "combined") if assessment_data else "combined"

    # Mock skill analysis
    skills = []
    if assessment_type == "technical":
        skills = ['coding']
    elif assessment_type == "soft-skills":
        skills = ['soft-skills']
    else:
        skills = ['coding', 'soft-skills']

    skill_analysis = []

    # Calculate scores for different components
    coding_score = 0
    communication_score = 0

    if submitted_data:
        # Calculate scores based on submitted data
        solutions = submitted_data.get('solutions', {})
        soft_skills_answers = submitted_data.get('softSkillsAnswers', {})

        coding_score = calculate_coding_score(solutions)
        communication_score = calculate_communication_score(soft_skills_answers)
    else:
        # Generate random scores for demo
        coding_score = random.randint(70, 95)
        communication_score = random.randint(60, 90)

    # Calculate skill proficiencies
    for skill in skills:
        # Weighted score based on component scores
        if skill == 'soft-skills':
            proficiency = communication_score
        elif skill == 'coding':
            proficiency = coding_score
        else:
            # Average of all scores for general skills
            proficiency = round((coding_score + communication_score) / 2, 2)

        skill_analysis.append({
            'skill': skill,
            'proficiency': proficiency,
            'questionsAttempted': random.randint(5, 10),
            'questionsCorrect': random.randint(3, 8),
            'recommendation': f'Continue practicing {skill} to improve your skills.'
        })

    # Calculate overall score using weighted average
    if assessment_type == "technical":
        overall_score = coding_score
    elif assessment_type == "soft-skills":
        overall_score = communication_score
    else:
        overall_score = round(
            coding_score * 0.6 +  # 60% weight to coding tasks
            communication_score * 0.4,  # 40% weight to communication
            2
        )

    # Generate recommendation based on scores and assessment type
    if assessment_type == "technical":
        if overall_score >= 85:
            recommendation = "Outstanding technical performance! You've demonstrated exceptional coding skills. Consider contributing to open-source projects and taking on complex technical challenges."
        elif overall_score >= 70:
            recommendation = "Great technical skills! You have strong programming abilities with just a few areas for improvement. Focus on advanced algorithms and system design."
        elif overall_score >= 50:
            recommendation = "Good technical foundation! You have decent programming skills but need to work on several areas. Dedicate more time to practice and review concepts."
        else:
            recommendation = "Keep working on technical skills! Identify your weak areas in programming and focus on building fundamental knowledge."
    elif assessment_type == "soft-skills":
        if overall_score >= 85:
            recommendation = "Outstanding soft skills performance! You've demonstrated exceptional communication and leadership abilities. Consider mentoring others and taking on leadership roles."
        elif overall_score >= 70:
            recommendation = "Great soft skills! You have strong communication and leadership abilities with just a few areas for improvement. Focus on advanced interpersonal skills."
        elif overall_score >= 50:
            recommendation = "Good soft skills foundation! You have decent communication skills but need to work on several areas. Dedicate more time to practice and seek feedback."
        else:
            recommendation = "Keep developing your soft skills! Identify your weak areas in communication and leadership and focus on building fundamental knowledge."
    else:
        # Combined assessment
        if overall_score >= 85:
            recommendation = "Outstanding performance! You've demonstrated exceptional skills across both technical and non-technical areas. Consider mentoring others and taking on leadership roles."
        elif overall_score >= 70:
            recommendation = "Great job! You have strong skills with just a few areas for improvement. Focus on your weaker domains to achieve excellence."
        elif overall_score >= 50:
            recommendation = "Good effort! You have a decent foundation but need to work on several areas. Dedicate more time to practice and review concepts."
        else:
            recommendation = "Keep working hard! Identify your weak areas and focus on building fundamental knowledge. Consider seeking additional resources or guidance."

    # Get time tracking data from assessment if available
    time_tracking = {
        'easy': random.randint(30, 60),
        'medium': random.randint(45, 90),
        'advanced': random.randint(60, 120)
    }

    if assessment_data and 'timing' in assessment_data:
        time_tracking = assessment_data['timing']

    return {
        'assessmentId': assessment_id,
        'assessmentType': assessment_type,
        'overallScore': overall_score,
        'score': overall_score,  # Added for compatibility with real-time dashboard
        'skillAnalysis': skill_analysis,
        'timeTracking': time_tracking,
        'recommendation': recommendation,
        'componentScores': {
            'coding': coding_score,
            'communication': communication_score
        }
    }

@bp.route('/<assessment_id>', methods=['GET'])
def get_analysis(assessment_id):
    """Get analysis results for an assessment"""
    # Check if we have submitted data for this assessment
    submitted_data = assessments.get(assessment_id, {})
    results = calculate_results(assessment_id, submitted_data)
    return jsonify(results)