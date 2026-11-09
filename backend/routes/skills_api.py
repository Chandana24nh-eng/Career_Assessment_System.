import json
from flask import Blueprint, jsonify, request
import os

bp = Blueprint('skills', __name__, url_prefix='/api/skills')

def load_job_roles_data():
    """Load job roles data from JSON files"""
    try:
        # Get the absolute path to the data directory
        # Use the main script's directory as the base
        base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        data_dir = os.path.join(base_dir, 'data', 'job_roles')

        # Load technical roles
        tech_file = os.path.join(data_dir, 'technical.json')
        with open(tech_file, 'r') as f:
            tech_data = json.load(f)

        # Load non-technical roles
        non_tech_file = os.path.join(data_dir, 'non_technical.json')
        with open(non_tech_file, 'r') as f:
            non_tech_data = json.load(f)

        return {'Technical': tech_data, 'Non-Technical': non_tech_data}
    except FileNotFoundError as e:
        print(f"File not found: {e}")
        return {}
    except Exception as e:
        print(f"Error loading job roles data: {e}")
        return {}

@bp.route('', methods=['GET'])
def get_skills():
    """Get skills for a job role"""
    job_role = request.args.get('jobRole')

    if not job_role:
        return jsonify({'error': 'Job role is required'}), 400

    try:
        # Try to parse job_role as JSON if it's an object string
        job_role_data = json.loads(job_role)
        if isinstance(job_role_data, dict) and 'job_role_name' in job_role_data:
            job_role_name = job_role_data['job_role_name']
            available_skills = job_role_data.get('available_required_skills', [])
        else:
            job_role_name = job_role
            available_skills = []
    except (json.JSONDecodeError, TypeError):
        # If it's not JSON, treat as a string
        job_role_name = job_role
        available_skills = []

    # Load job roles data
    job_roles_data = load_job_roles_data()

    # Find skills for the job role
    all_required_skills = []

    # Search through both technical and non-technical roles
    for category, data in job_roles_data.items():
        if 'roles' in data:
            for role in data['roles']:
                if role.get('job_role_name') == job_role_name:
                    all_required_skills = role.get('required_skills', [])
                    break

        if all_required_skills:  # If we found skills, break out of the outer loop too
            break

    # If available_skills is provided (from frontend), use it
    if available_skills:
        # Filter to only include available skills
        filtered_skills = [skill for skill in all_required_skills if skill in available_skills]
    else:
        # Otherwise, use all required skills
        filtered_skills = all_required_skills

    # Convert to skill objects with descriptions
    skill_objects = []
    for skill in filtered_skills:
        skill_objects.append({
            'name': skill,
            'description': f'Description for {skill}',
            'required': skill in all_required_skills,
            'available': skill in filtered_skills
        })

    return jsonify(skill_objects)