import json
from flask import Blueprint, jsonify, request
import os

bp = Blueprint('skills', __name__, url_prefix='/api/skills')


def _data_dir():
    base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    return os.path.join(base_dir, 'data', 'job_roles')


def load_job_roles_data():
    """Load job roles data from JSON files"""
    try:
        data_dir = _data_dir()
        with open(os.path.join(data_dir, 'technical.json'), 'r', encoding='utf-8') as f:
            tech_data = json.load(f)
        with open(os.path.join(data_dir, 'non_technical.json'), 'r', encoding='utf-8') as f:
            non_tech_data = json.load(f)
        return {'Technical': tech_data, 'Non-Technical': non_tech_data}
    except Exception as e:
        print(f"Error loading job roles data: {e}")
        return {}


@bp.route('', methods=['GET'])
def get_skills():
    """Get skills for a job role, filtered to the requested category if provided."""
    job_role = request.args.get('jobRole')
    category_param = request.args.get('category', '').strip()

    if not job_role:
        return jsonify({'error': 'Job role is required'}), 400

    try:
        job_role_data = json.loads(job_role)
        if isinstance(job_role_data, dict) and 'job_role_name' in job_role_data:
            job_role_name = job_role_data['job_role_name']
            available_skills = job_role_data.get('available_required_skills', [])
            if not category_param and job_role_data.get('category'):
                cat_raw = str(job_role_data['category']).lower()
                category_param = 'Technical' if cat_raw == 'technical' else 'Non-Technical'
        else:
            job_role_name = job_role
            available_skills = []
    except (json.JSONDecodeError, TypeError):
        job_role_name = job_role
        available_skills = []

    job_roles_data = load_job_roles_data()
    search_categories = [category_param] if category_param in job_roles_data else list(job_roles_data.keys())

    all_required_skills = []
    for cat in search_categories:
        data = job_roles_data.get(cat, {})
        for role in data.get('roles', []):
            if role.get('job_role_name') == job_role_name:
                all_required_skills = role.get('required_skills', [])
                break
        if all_required_skills:
            break

    if available_skills:
        filtered_skills = [skill for skill in all_required_skills if skill in available_skills]
        if not filtered_skills:
            filtered_skills = all_required_skills
    else:
        filtered_skills = all_required_skills

    skill_objects = []
    for skill in filtered_skills:
        pretty = skill.replace('_', ' ').title()
        skill_objects.append({
            'name': skill,
            'displayName': pretty,
            'description': f'Assess your proficiency in {pretty}',
            'required': skill in all_required_skills,
            'available': True
        })

    return jsonify(skill_objects)
