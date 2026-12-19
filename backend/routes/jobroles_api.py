from flask import Blueprint, jsonify, request
import json
import os

bp = Blueprint('jobroles', __name__, url_prefix='/api/jobRoles')


def _project_root():
    return os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def get_available_skills(category=None):
    """Get available skill datasets strictly for the requested category (or all if omitted)."""
    available_skills = set()
    root = _project_root()

    folders = []
    if category == "Technical":
        folders = ["technical"]
    elif category == "Non-Technical":
        folders = ["non_technical"]
    else:
        folders = ["technical", "non_technical"]

    for folder in folders:
        skill_dir = os.path.join(root, "data", "skills", folder)
        if os.path.exists(skill_dir):
            for f in os.listdir(skill_dir):
                if not f.endswith(".json"):
                    continue
                skill_name = f[:-5]
                for suffix in ("_extended", "_advanced"):
                    if skill_name.endswith(suffix):
                        skill_name = skill_name[: -len(suffix)]
                        break
                available_skills.add(skill_name)

    return available_skills


def load_job_roles(category):
    """Load job roles from JSON files"""
    try:
        data_dir = os.path.join(_project_root(), "data", "job_roles")
        if category == "Technical":
            file_path = os.path.join(data_dir, "technical.json")
        elif category == "Non-Technical":
            file_path = os.path.join(data_dir, "non_technical.json")
        else:
            return None

        with open(file_path, "r", encoding="utf-8") as f:
            data = json.load(f)
            return data.get("roles", [])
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

    available_skills = get_available_skills(category)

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
