from flask import Blueprint, jsonify, request
import json
import os

bp = Blueprint('recommendation', __name__, url_prefix='/api/recommendations')


def calculate_match_percentage(user_skills, required_skills):
    """Calculate match percentage between user skills and job role requirements"""
    if not required_skills:
        return 0
    user_set = {str(s).strip().lower().replace(' ', '_') for s in user_skills}
    req_set = [str(s).strip().lower().replace(' ', '_') for s in required_skills]
    matching_skills = [skill for skill in req_set if skill in user_set]
    return int((len(matching_skills) / len(req_set)) * 100)


def _load_roles_mapping(file_path):
    mapping = {}
    with open(file_path, "r", encoding="utf-8") as f:
        data = json.load(f)
    if isinstance(data, dict) and data.get("skillsMapping"):
        mapping.update(data["skillsMapping"])
    for role in data.get("roles", []):
        name = role.get("job_role_name")
        skills = role.get("required_skills", [])
        if name and skills:
            mapping[name] = skills
    return mapping


def generate_career_recommendations(assessment_data):
    """Generate career recommendations based on assessment data"""
    track = assessment_data.get("track", "both")
    assessment_type = assessment_data.get("assessmentType", "combined")
    if assessment_type == "technical":
        track = "technical"
    elif assessment_type == "soft-skills":
        track = "nonTechnical"

    user_skills = assessment_data.get("selectedSkills", [])
    job_role = assessment_data.get("jobRole", "")

    base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    job_roles_dir = os.path.join(base_dir, "data", "job_roles")

    technical_roles_data = {}
    non_technical_roles_data = {}

    try:
        tech_path = os.path.join(job_roles_dir, "technical.json")
        if os.path.exists(tech_path):
            technical_roles_data = _load_roles_mapping(tech_path)
        nontech_path = os.path.join(job_roles_dir, "non_technical.json")
        if os.path.exists(nontech_path):
            non_technical_roles_data = _load_roles_mapping(nontech_path)
    except Exception as e:
        print(f"Error loading job roles data: {e}")

    all_roles_data = {}
    if track in ("technical", "both"):
        all_roles_data.update(technical_roles_data)
    if track in ("nonTechnical", "both"):
        all_roles_data.update(non_technical_roles_data)

    user_norm = {str(s).strip().lower().replace(' ', '_') for s in user_skills}
    recommendations = []

    for role_name, required_skills in all_roles_data.items():
        match_percentage = calculate_match_percentage(user_skills, required_skills)
        # Boost slightly if this was the target job role and at least one skill matches
        if job_role and role_name.lower() == str(job_role).lower() and match_percentage > 0:
            match_percentage = max(match_percentage, 65)

        matched_skills = [s for s in required_skills if s.lower().replace(' ', '_') in user_norm]
        if match_percentage >= 25 or (matched_skills and len(recommendations) < 6):
            growth_potential = "High" if match_percentage >= 75 else "Medium" if match_percentage >= 50 else "Developing"
            missing_skills = [s for s in required_skills if s.lower().replace(' ', '_') not in user_norm]
            recommendations.append({
                'name': role_name,
                'reason': f"Matched {len(matched_skills)}/{len(required_skills)} required skills ({', '.join(s.replace('_', ' ').title() for s in matched_skills[:4])})",
                'matchPercentage': match_percentage,
                'matchedSkills': matched_skills,
                'missingSkills': missing_skills,
                'growthPotential': growth_potential,
                'marketDemand': "High" if match_percentage >= 70 else "Medium",
                'suggestedImprovements': f"Focus on developing: {', '.join(s.replace('_', ' ').title() for s in missing_skills[:3])}" if missing_skills else "Strong skill alignment for this role!"
            })

    recommendations.sort(key=lambda x: x['matchPercentage'], reverse=True)
    recommendations = recommendations[:9]

    skills_based_recommendations = []
    seen_roles = set()
    for skill in user_skills:
        sk_norm = str(skill).strip().lower().replace(' ', '_')
        for role_name, required_skills in all_roles_data.items():
            req_norm = [s.lower().replace(' ', '_') for s in required_skills]
            if sk_norm in req_norm and role_name not in seen_roles:
                match_pct = calculate_match_percentage(user_skills, required_skills)
                matched_skills = [s for s in required_skills if s.lower().replace(' ', '_') in user_norm]
                missing_skills = [s for s in required_skills if s.lower().replace(' ', '_') not in user_norm]
                skills_based_recommendations.append({
                    'jobRole': role_name,
                    'skillsMatched': [s.replace('_', ' ').title() for s in matched_skills],
                    'careerLevel': "Entry to Mid" if match_pct < 55 else "Mid to Senior" if match_pct < 80 else "Senior",
                    'matchedSkillCount': len(matched_skills),
                    'totalRequiredSkills': len(required_skills),
                    'suggestedImprovements': f"Develop: {', '.join(s.replace('_', ' ').title() for s in missing_skills[:2])}" if missing_skills else "All core skills matched"
                })
                seen_roles.add(role_name)
                if len(skills_based_recommendations) >= 10:
                    break
        if len(skills_based_recommendations) >= 10:
            break

    return {
        "recommendedRoles": recommendations,
        "skillsBasedRecommendations": skills_based_recommendations,
        "eligibilityReason": f"Based on your selected skills: {', '.join(s.replace('_', ' ').title() for s in user_skills)}"
    }


@bp.route('/<assessment_id>', methods=['GET'])
def get_recommendations(assessment_id):
    """Get career recommendations for an assessment"""
    try:
        from .questions_api import get_assessment_record
        assessment_data = get_assessment_record(assessment_id) or {}
    except Exception:
        return jsonify({"error": "Assessment not found"}), 404

    if not assessment_data:
        return jsonify({"error": "Assessment not found"}), 404

    career_data = generate_career_recommendations(assessment_data)
    return jsonify({
        "assessmentId": assessment_id,
        "recommendedRoles": career_data["recommendedRoles"],
        "skillsBasedRecommendations": career_data["skillsBasedRecommendations"],
        "eligibilityReason": career_data["eligibilityReason"]
    })
