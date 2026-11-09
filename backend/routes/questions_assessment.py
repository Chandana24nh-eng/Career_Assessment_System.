from flask import Blueprint, jsonify, request
import json
import os
import random
import copy
import uuid
from datetime import datetime

bp = Blueprint('questions_assessment', __name__, url_prefix='/api/questions-assessment')

# In-memory storage
assessments = {}

def load_general_questions():
    """Loads general question bank"""
    try:
        base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        qpath = os.path.join(base_dir, "data", "general_questions.json")
        with open(qpath, "r") as f:
            return json.load(f).get("questions", {})
    except:
        return {"easy": [], "medium": [], "advanced": []}

def load_soft_skills_questions(job_role: str):
    """Load soft skills questions for specific job role"""
    try:
        base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        soft_dir = os.path.join(base_dir, "data", "soft_skills")

        filename = job_role.lower().replace(" ", "_") + ".json"
        fp = os.path.join(soft_dir, filename)

        if os.path.exists(fp):
            with open(fp, "r") as f:
                return json.load(f).get("questions", {})

        with open(os.path.join(soft_dir, "general.json"), "r") as f:
            return json.load(f).get("questions", {})
    except:
        return {}

def pick_random(arr, count):
    """Pick N random items"""
    if len(arr) <= count:
        return arr
    return random.sample(arr, count)

def convert_to_open_ended(question):
    """Convert a multiple choice question to open-ended by removing options"""
    converted = copy.deepcopy(question)
    converted.pop('options', None)
    converted.pop('correct_answer', None)
    return converted

def _generate_assessment_logic(data):
    """Generate questions assessment with the new structure"""
    user_id = data.get("userId")
    job_role = data.get("jobRole")
    selected_skills = data.get("selectedSkills", [])

    if not user_id or not job_role or not selected_skills:
        return {"error": "userId, jobRole, selectedSkills required"}, 400

    assessment_id = f"assessment_{uuid.uuid4()}"

    assessment_data = {
        "assessmentId": assessment_id,
        "userId": user_id,
        "jobRole": job_role,
        "selectedSkills": selected_skills,
        "general": {"easy": [], "medium": [], "advanced": []},
        "softSkills": {"easy": [], "medium": [], "advanced": []},
        "timing": {
            "easy": {"start": None, "end": None, "duration": 0},
            "medium": {"start": None, "end": None, "duration": 0},
            "advanced": {"start": None, "end": None, "duration": 0}
        },
        "answers": {},
        "softSkillsAnalysis": {}
    }

    # Load general questions
    general_questions = load_general_questions()

    # Load soft skills questions
    soft_data = load_soft_skills_questions(job_role)

    # Generate questions for each level
    for level in ["easy", "medium", "advanced"]:
        # GENERAL: 25-30 questions
        general_pool = general_questions.get(level, [])
        g_take = min(random.randint(25, 30), len(general_pool))
        general_selected = pick_random(general_pool, g_take)

        for i, q in enumerate(general_selected):
            item = copy.deepcopy(q)
            if "id" not in item:
                item["id"] = f"general-{level}-{i+1}"
            assessment_data["general"][level].append(item)

        # SOFT SKILLS: 4-5 questions
        soft_pool = soft_data.get(level, [])

        # Get open-ended questions first
        soft_selected_pool = [q for q in soft_pool if 'options' not in q]

        # If not enough open-ended questions, convert some multiple choice
        if len(soft_selected_pool) < 4:
            mcq_questions = [q for q in soft_pool if 'options' in q]
            for q in mcq_questions:
                converted = convert_to_open_ended(q)
                soft_selected_pool.append(converted)

        # Select 4-5 questions
        s_take = min(random.randint(4, 5), len(soft_selected_pool))
        soft_selected = pick_random(soft_selected_pool, s_take)

        for i, q in enumerate(soft_selected):
            item = copy.deepcopy(q)
            item["skill"] = "soft-skills"
            if "id" not in item:
                item["id"] = f"soft-{level}-{i+1}"
            assessment_data["softSkills"][level].append(item)

    assessments[assessment_id] = assessment_data
    return {"assessmentId": assessment_id}, 200

def analyze_soft_skills_answer(answer, question):
    """Analyze a soft skills answer (simplified for demo)"""
    return {
        "score": random.randint(60, 90),
        "feedback": "Good response with relevant points.",
        "improvementAreas": ["Specificity", "Examples"],
        "strengths": ["Clear structure", "Relevant content"]
    }

@bp.route("/", methods=["POST"])
def generate_assessment():
    """Generate new questions assessment"""
    data = request.get_json()
    result, status = _generate_assessment_logic(data)
    return jsonify(result), status

@bp.route("/<assessment_id>/<level>", methods=["GET"])
def get_questions_by_level(assessment_id, level):
    """Get questions for a specific level"""
    if level not in ["easy", "medium", "advanced"]:
        return jsonify({"error": "Invalid level"}), 400

    if assessment_id not in assessments:
        return jsonify({"error": "Not found"}), 404

    asmt = assessments[assessment_id]

    if asmt["timing"][level]["start"] is None:
        asmt["timing"][level]["start"] = datetime.now().isoformat()

    questions_data = {
        "general": asmt["general"].get(level, []),
        "softSkills": asmt["softSkills"].get(level, [])
    }

    data = {
        "assessmentId": assessment_id,
        "level": level,
        "questions": questions_data,
        "timing": asmt["timing"][level]
    }

    return jsonify(data)

@bp.route("/<assessment_id>/submit", methods=["POST"])
def submit_answers(assessment_id):
    """Submit answers and get analysis"""
    if assessment_id not in assessments:
        return jsonify({"error": "Assessment not found"}), 404

    data = request.get_json()
    answers = data.get("answers", {})

    asmt = assessments[assessment_id]
    asmt["answers"] = answers

    # Perform analysis
    analysis_results = {"softSkills": {}}

    # Analyze soft skills answers
    for level in ["easy", "medium", "advanced"]:
        level_questions = asmt["softSkills"][level]
        for question in level_questions:
            q_id = question["id"]
            if q_id in answers:
                analysis_results["softSkills"][q_id] = analyze_soft_skills_answer(answers[q_id], question)
                asmt["softSkillsAnalysis"][q_id] = analysis_results["softSkills"][q_id]

    return jsonify({
        "assessmentId": assessment_id,
        "analysis": analysis_results
    })

@bp.route("/<assessment_id>/results", methods=["GET"])
def get_results(assessment_id):
    """Get comprehensive results for dashboard"""
    if assessment_id not in assessments:
        return jsonify({"error": "Assessment not found"}), 404

    asmt = assessments[assessment_id]

    # Calculate scores
    total_questions = 0
    answered_questions = 0
    correct_answers = 0

    # Count soft skills questions
    for level in ["easy", "medium", "advanced"]:
        total_questions += len(asmt["softSkills"][level])
        for question in asmt["softSkills"][level]:
            q_id = question["id"]
            if q_id in asmt["answers"]:
                answered_questions += 1
                # Check if answer is correct (simplified for now)
                if q_id in asmt["softSkillsAnalysis"]:
                    correct_answers += 1 if asmt["softSkillsAnalysis"][q_id].get("score", 0) >= 70 else 0

    # Calculate overall score (simplified)
    overall_score = int((correct_answers / total_questions) * 100) if total_questions > 0 else 0

    results = {
        "assessmentId": assessment_id,
        "userId": asmt["userId"],
        "userName": asmt["userId"],
        "jobRole": asmt["jobRole"],
        "selectedSkills": asmt["selectedSkills"],
        "score": overall_score,
        "overallScore": overall_score,
        "totalQuestions": total_questions,
        "answeredQuestions": answered_questions,
        "correctAnswers": correct_answers,
        "timeTracking": asmt["timing"],
        "questions": [],
        "skillAnalysis": [],
        "recommendation": "",
        "improvementRecommendations": {
            "technical": [],
            "softSkills": [],
            "overall": ""
        }
    }

    # Add soft skills questions to results
    for level in ["easy", "medium", "advanced"]:
        for question in asmt["softSkills"][level]:
            q_id = question["id"]
            analysis = asmt["softSkillsAnalysis"].get(q_id, {})
            is_correct = analysis.get("score", 0) >= 70 if analysis else False

            results["questions"].append({
                "id": q_id,
                "question": question["question"],
                "level": level,
                "skill": question["skill"],
                "userAnswer": asmt["answers"].get(q_id),
                "isCorrect": is_correct,
                "analysis": analysis
            })

    # Skill analysis
    soft_skills = {}

    for level in ["easy", "medium", "advanced"]:
        for question in asmt["softSkills"][level]:
            skill = question["skill"]
            if skill not in soft_skills:
                soft_skills[skill] = {"questions": 0, "correct": 0, "analyses": []}
            soft_skills[skill]["questions"] += 1
            q_id = question["id"]
            if q_id in asmt["answers"]:
                is_correct = False
                if q_id in asmt["softSkillsAnalysis"]:
                    is_correct = asmt["softSkillsAnalysis"][q_id].get("score", 0) >= 70
                if is_correct:
                    soft_skills[skill]["correct"] += 1
                if q_id in asmt["softSkillsAnalysis"]:
                    soft_skills[skill]["analyses"].append(asmt["softSkillsAnalysis"][q_id])

    # Generate soft skills analysis
    for skill, data in soft_skills.items():
        proficiency = int((data["correct"] / data["questions"]) * 100) if data["questions"] > 0 else 0

        # Extract improvement areas and strengths
        improvement_areas = []
        strengths = []

        for analysis in data["analyses"]:
            if "improvementAreas" in analysis:
                improvement_areas.extend(analysis["improvementAreas"])
            if "strengths" in analysis:
                strengths.extend(analysis["strengths"])

        # Remove duplicates
        improvement_areas = list(set(improvement_areas))
        strengths = list(set(strengths))

        results["skillAnalysis"].append({
            "skill": skill,
            "questionsAttempted": data["questions"],
            "questionsCorrect": data["correct"],
            "proficiency": proficiency,
            "recommendation": f"Continue developing your {skill} skills.",
            "improvementAreas": improvement_areas[:3],
            "strengths": strengths[:3]
        })

        # Add to improvement recommendations
        if proficiency < 70:
            results["improvementRecommendations"]["softSkills"].append({
                "skill": skill,
                "proficiency": proficiency,
                "areasToImprove": improvement_areas[:3],
                "resources": [
                    f"Workshops for {skill}",
                    f"Books on {skill}",
                    f"Practice scenarios for {skill}"
                ]
            })

    # Generate dynamic recommendation
    avg_proficiency = sum([skill["proficiency"] for skill in results["skillAnalysis"]]) / len(results["skillAnalysis"]) if results["skillAnalysis"] else 0

    if avg_proficiency >= 80:
        results["recommendation"] = "Excellent work! Your soft skills are at an advanced level."
        results["improvementRecommendations"]["overall"] = "You're performing at an advanced level. Consider mentoring others."
    elif avg_proficiency >= 60:
        results["recommendation"] = "Good job! You have a solid foundation in soft skills."
        results["improvementRecommendations"]["overall"] = "You have a good foundation but can improve."
    else:
        results["recommendation"] = "Keep practicing! Focus on fundamentals."
        results["improvementRecommendations"]["overall"] = "Focus on building fundamental knowledge."

    return jsonify(results)