from flask import Blueprint, jsonify, request
import json
import os
import random

bp = Blueprint('coding_tasks', __name__, url_prefix='/api/codingTasks')

def load_coding_tasks(skill_name):
    """Load coding tasks for a specific skill"""
    try:
        # Get the absolute path to the data directory
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        coding_tasks_dir = os.path.join(base_dir, 'data', 'coding_tasks')

        # Convert skill name to filename
        filename = skill_name.lower().replace(' ', '_') + '.json'
        file_path = os.path.join(coding_tasks_dir, filename)

        # If specific skill file doesn't exist, try generic language files
        if not os.path.exists(file_path):
            # Try common programming languages
            language_files = ['python.json', 'javascript.json', 'java.json']
            for lang_file in language_files:
                lang_path = os.path.join(coding_tasks_dir, lang_file)
                if os.path.exists(lang_path):
                    file_path = lang_path
                    break

        with open(file_path, 'r') as f:
            data = json.load(f)
            return data.get('tasks', [])
    except FileNotFoundError as e:
        print(f"File not found: {e}")
        return []
    except Exception as e:
        print(f"Error loading coding tasks: {e}")
        return []

def categorize_tasks_by_difficulty(tasks):
    """Categorize coding tasks by difficulty level"""
    categorized = {
        'easy': [],
        'medium': [],
        'hard': []
    }

    for task in tasks:
        difficulty = task.get('difficulty', 'medium').lower()
        if difficulty in categorized:
            categorized[difficulty].append(task)
        else:
            categorized['medium'].append(task)

    return categorized

@bp.route('', methods=['POST'])
def get_coding_tasks():
    """Get coding tasks for selected skills"""
    data = request.get_json()
    user_id = data.get('userId')
    selected_skills = data.get('selectedSkills', [])

    if not user_id or not selected_skills:
        return jsonify({'error': 'userId and selectedSkills are required'}), 400

    # Initialize response structure
    response = {
        'codingTasks': {
            'easy': [],
            'medium': [],
            'hard': []
        }
    }

    # For each selected skill, load coding tasks
    for skill in selected_skills:
        tasks = load_coding_tasks(skill)
        categorized_tasks = categorize_tasks_by_difficulty(tasks)

        # Add exactly 25-30 tasks from each difficulty level per skill
        for level in ['easy', 'medium', 'hard']:
            level_tasks = categorized_tasks.get(level, [])
            # Get exactly 25-30 random tasks for this skill and difficulty level
            task_count = min(random.randint(25, 30), len(level_tasks))
            selected_tasks = random.sample(level_tasks, task_count) if level_tasks and task_count > 0 else []

            # Add skill information to each task
            for task in selected_tasks:
                task['skill'] = skill
                response['codingTasks'][level].append(task)

    # Ensure we have exactly 25-30 tasks per level (total 75-90 tasks)
    # If we have more than 30 per level, trim to exactly 30
    for level in ['easy', 'medium', 'hard']:
        if len(response['codingTasks'][level]) > 30:
            response['codingTasks'][level] = random.sample(response['codingTasks'][level], 30)

    # Shuffle tasks to mix them up
    for level in ['easy', 'medium', 'hard']:
        random.shuffle(response['codingTasks'][level])

    return jsonify(response)