from flask import Blueprint, jsonify, request
import random
import json
import os

bp = Blueprint('recommendation', __name__, url_prefix='/api/recommendations')

def calculate_match_percentage(user_skills, required_skills):
    """Calculate match percentage between user skills and job role requirements"""
    if not required_skills:
        return 0

    matching_skills = [skill for skill in required_skills if skill.lower() in [s.lower() for s in user_skills]]
    return int((len(matching_skills) / len(required_skills)) * 100)

def get_user_skill_proficiencies(assessment_data):
    """Extract user skill proficiencies from assessment data"""
    skill_proficiencies = {}

    # Get skill analysis data
    skill_analysis = assessment_data.get("skillAnalysis", [])
    for skill_data in skill_analysis:
        skill_name = skill_data.get("skill", "")
        proficiency = skill_data.get("proficiency", 0)
        skill_proficiencies[skill_name] = proficiency

    return skill_proficiencies

def generate_career_recommendations(assessment_data):
    """Generate career recommendations based on assessment data"""
    # Get assessment type and track
    assessment_type = assessment_data.get("assessmentType", "combined")
    track = assessment_data.get("track", "both")
    user_skills = assessment_data.get("selectedSkills", [])
    job_role = assessment_data.get("jobRole", "")

    # Load job roles based on track
    base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    job_roles_dir = os.path.join(base_dir, "data", "job_roles")

    technical_roles_data = {}
    non_technical_roles_data = {}

    try:
        # Load technical roles
        with open(os.path.join(job_roles_dir, "technical.json"), "r") as f:
            technical_data = json.load(f)
            technical_roles_data = technical_data.get("skillsMapping", {})

        # Load non-technical roles
        with open(os.path.join(job_roles_dir, "non_technical.json"), "r") as f:
            non_technical_data = json.load(f)
            non_technical_roles_data = non_technical_data.get("skillsMapping", {})
    except Exception as e:
        print(f"Error loading job roles data: {e}")
        # Fallback to sample roles if files can't be loaded
        technical_roles_data = {
            'Software Engineer': ['Python', 'Java', 'JavaScript', 'Git', 'Docker'],
            'Data Scientist': ['Python', 'R', 'SQL', 'Machine Learning', 'Statistics'],
            'DevOps Engineer': ['Docker', 'Kubernetes', 'CI/CD', 'AWS', 'Linux'],
            'Storage Engineer': ['Storage Systems', 'Backup', 'Recovery', 'SAN', 'NAS'],
            'Senior Business Intelligence Analyst': ['SQL', 'Data Analysis', 'Business Intelligence', 'Tableau', 'Power BI'],
            'Principal DevOps Engineer': ['Docker', 'Kubernetes', 'CI/CD', 'AWS', 'Azure', 'Terraform'],
            'AI Research Scientist': ['Machine Learning', 'Deep Learning', 'Python', 'TensorFlow', 'Research']
        }

        non_technical_roles_data = {
            'Project Manager': ['Project Management', 'Leadership', 'Communication', 'Planning'],
            'Business Analyst': ['Business Analysis', 'Requirements Gathering', 'Process Modeling'],
            'Marketing Manager': ['Marketing Strategy', 'Campaign Management', 'Analytics']
        }

    # Generate recommendations based on track
    recommendations = []

    # Combine all roles for processing
    all_roles_data = {}
    if track == "technical" or track == "both":
        all_roles_data.update(technical_roles_data)
    if track == "nonTechnical" or track == "both":
        all_roles_data.update(non_technical_roles_data)

    # Calculate match percentages for each role
    for role_name, required_skills in all_roles_data.items():
        match_percentage = calculate_match_percentage(user_skills, required_skills)

        # Calculate matched skills
        matched_skills = [skill for skill in required_skills if skill.lower() in [s.lower() for s in user_skills]]

        # Only include roles with reasonable match percentages
        if match_percentage >= 30:  # Lowered threshold to include more recommendations
            growth_potential = "High" if match_percentage >= 85 else "Medium" if match_percentage >= 70 else "Low"

            # Calculate skills gap
            missing_skills = [skill for skill in required_skills if skill.lower() not in [s.lower() for s in user_skills]]

            recommendations.append({
                'name': role_name,
                'reason': f"Based on your selected skills: {', '.join(user_skills)}",
                'matchPercentage': match_percentage,
                'matchedSkills': matched_skills,
                'missingSkills': missing_skills,
                'growthPotential': growth_potential,
                'marketDemand': "High" if match_percentage >= 80 else "Medium" if match_percentage >= 65 else "Low",
                'suggestedImprovements': f"To improve your match for {role_name}, focus on developing: {', '.join(missing_skills[:3]) if missing_skills else 'Continue building on your existing skills'}"
            })

    # Sort by match percentage (descending) and take top 10
    recommendations.sort(key=lambda x: x['matchPercentage'], reverse=True)
    recommendations = recommendations[:10]

    # Generate skills-based career recommendations
    skills_based_recommendations = []

    # For each selected skill, find related job roles
    for skill in user_skills:
        for role_name, required_skills in all_roles_data.items():
            if skill.lower() in [s.lower() for s in required_skills]:
                match_percentage = calculate_match_percentage([skill], required_skills)

                # Calculate how many of the required skills the user has
                matched_skills = [req_skill for req_skill in required_skills if req_skill.lower() in [s.lower() for s in user_skills]]
                missing_skills = [req_skill for req_skill in required_skills if req_skill.lower() not in [s.lower() for s in user_skills]]

                skills_based_recommendations.append({
                    'jobRole': role_name,
                    'skillsMatched': [skill],
                    'careerLevel': "Entry to Mid" if match_percentage < 60 else "Mid to Senior" if match_percentage < 80 else "Senior",
                    'matchedSkillCount': len(matched_skills),
                    'totalRequiredSkills': len(required_skills),
                    'suggestedImprovements': f"To improve your chances for {role_name}, develop: {', '.join(missing_skills[:2]) if missing_skills else 'Continue building on your existing skills'}"
                })

    # Remove duplicates based on job role
    unique_skills_recommendations = []
    seen_roles = set()
    for rec in skills_based_recommendations:
        if rec['jobRole'] not in seen_roles:
            unique_skills_recommendations.append(rec)
            seen_roles.add(rec['jobRole'])

    # Limit to top 10 skills-based recommendations
    unique_skills_recommendations = unique_skills_recommendations[:10]

    return {
        "recommendedRoles": recommendations,
        "skillsBasedRecommendations": unique_skills_recommendations,
        "eligibilityReason": f"Based on your selected skills: {', '.join(user_skills)}"
    }

@bp.route('/<assessment_id>', methods=['GET'])
def get_recommendations(assessment_id):
    """Get career recommendations for an assessment"""
    # Try to get assessment data from questions API
    try:
        from .questions_api import assessments as questions_assessments
        assessment_data = questions_assessments.get(assessment_id, {})
    except:
        return jsonify({"error": "Assessment not found"}), 404

    if not assessment_data:
        return jsonify({"error": "Assessment not found"}), 404

    # Generate career recommendations
    career_data = generate_career_recommendations(assessment_data)

    return jsonify({
        "assessmentId": assessment_id,
        "recommendedRoles": career_data["recommendedRoles"],
        "eligibilityReason": career_data["eligibilityReason"]
    })