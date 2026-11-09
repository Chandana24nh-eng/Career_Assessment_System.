from flask import Blueprint, jsonify, request
import json
import os

bp = Blueprint('jobroles', __name__, url_prefix='/api/jobRoles')


def get_available_skills():
    """Get all available skill datasets"""
    available_skills = set()

    # Check technical skills directory
    tech_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'data', 'skills', 'technical')
    if os.path.exists(tech_dir):
        for f in os.listdir(tech_dir):
            if f.endswith('_extended.json'):
                skill_name = f.replace('_extended.json', '')
                available_skills.add(skill_name)

    # Check non-technical skills directory
    nontech_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'data', 'skills', 'non_technical')
    if os.path.exists(nontech_dir):
        for f in os.listdir(nontech_dir):
            if f.endswith('_extended.json'):
                skill_name = f.replace('_extended.json', '')
                available_skills.add(skill_name)

    return available_skills

def load_job_roles(category):
    """Load job roles from JSON files"""
    try:
        # Get the absolute path to the data directory
        # First try relative to current working directory
        base_dir = os.getcwd()
        data_dir = os.path.join(base_dir, '..', 'data', 'job_roles')  # Go up one level to project root

        if category == "Technical":
            file_path = os.path.join(data_dir, 'technical.json')
        elif category == "Non-Technical":
            file_path = os.path.join(data_dir, 'non_technical.json')
        else:
            return None

        with open(file_path, 'r') as f:
            data = json.load(f)
            return data.get('roles', [])
    except FileNotFoundError as e:
        print(f"File not found in relative path: {e}")
        # Try absolute path from script location
        try:
            script_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
            data_dir = os.path.join(script_dir, 'data', 'job_roles')

            if category == "Technical":
                file_path = os.path.join(data_dir, 'technical.json')
            elif category == "Non-Technical":
                file_path = os.path.join(data_dir, 'non_technical.json')
            else:
                return None

            with open(file_path, 'r') as f:
                data = json.load(f)
                return data.get('roles', [])
        except FileNotFoundError as e2:
            print(f"Absolute path also failed: {e2}")
            return []
    except Exception as e:
        print(f"Error loading job roles: {e}")
        return []

@bp.route('', methods=['GET'])
def get_job_roles():
    """Get job roles by category"""
    category = request.args.get('category')

    if not category:
        return jsonify({'error': 'Category is required'}), 400

    roles = load_job_roles(category)

    if roles is None:
        return jsonify({'error': 'Invalid category'}), 400

    # Get available skills to check which job roles have all required skills available
    available_skills = get_available_skills()

    # Process roles to include skill availability information
    processed_roles = []
    for role in roles:
        required_skills = role.get('required_skills', [])
        available_required_skills = [skill for skill in required_skills if skill in available_skills]
        unavailable_skills = [skill for skill in required_skills if skill not in available_skills]

        role_info = {
            'job_role_name': role['job_role_name'],
            'job_role_id': role.get('job_role_id', ''),
            'category': role.get('category', ''),
            'required_skills': required_skills,
            'available_required_skills': available_required_skills,
            'unavailable_skills': unavailable_skills,
            'all_skills_available': len(unavailable_skills) == 0
        }
        processed_roles.append(role_info)

    return jsonify(processed_roles)