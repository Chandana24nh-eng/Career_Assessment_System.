import os
import json
import random
import re
from collections import defaultdict

# Create skills directory if it doesn't exist
os.makedirs('data/skills', exist_ok=True)

# Load job roles
def load_job_roles():
    with open('data/job_roles/technical.json', 'r') as f:
        technical_roles = json.load(f)['roles']
    with open('data/job_roles/non_technical.json', 'r') as f:
        non_technical_roles = json.load(f)['roles']
    return technical_roles + non_technical_roles

# Sanitize filename
def sanitize_filename(name):
    # Replace any non-alphanumeric characters (except underscore) with underscore
    sanitized = re.sub(r'[^a-zA-Z0-9_]', '_', name.lower())
    # Remove multiple consecutive underscores
    sanitized = re.sub(r'_+', '_', sanitized)
    # Remove leading/trailing underscores
    sanitized = sanitized.strip('_')
    return sanitized

# Generate a comprehensive list of skills
def generate_skills_for_role(role, count=5):
    # Simplified version for testing
    prefixes = ['Advanced', 'Expert', 'Professional']
    technologies = ['Python', 'JavaScript', 'Java']
    categories = ['Development', 'Programming', 'Design']
    specializations = ['Algorithms', 'Data Structures', 'System Design']

    skills = []
    for i in range(count):
        prefix = random.choice(prefixes)
        tech = random.choice(technologies)
        category = random.choice(categories)
        spec = random.choice(specializations)

        # Create skill name with role context
        skill_name = f"{prefix} {tech} {category} {spec} for {role}"
        skills.append(skill_name)

    return skills

# Generate questions for a skill
def generate_questions(skill_name, count=10):
    questions = []

    # Simple question templates
    templates = [
        "What is {topic} in {skill}?",
        "Explain {topic} in {skill}.",
        "How to implement {topic} in {skill}?"
    ]

    topics = ["algorithms", "data structures", "design patterns"]

    for i in range(count):
        template = random.choice(templates)
        topic = random.choice(topics)

        question_text = template.format(topic=topic, skill=skill_name)

        # Generate options
        options = [
            f"Option A for {topic} in {skill_name}",
            f"Option B for {topic} in {skill_name}",
            f"Option C for {topic} in {skill_name}",
            f"Option D for {topic} in {skill_name}"
        ]

        question = {
            "id": f"{sanitize_filename(skill_name)}-{i+1}",
            "question": question_text,
            "options": options,
            "correct_answer": random.randint(0, 3)
        }
        questions.append(question)

    return questions

# Create a skill file
def create_skill_file(skill_name, job_roles):
    # Distribute questions across difficulty levels
    total_questions = 10
    questions = generate_questions(skill_name, total_questions)

    # Split questions into levels (easy, medium, advanced)
    questions_per_level = total_questions // 3
    easy_questions = questions[:questions_per_level]
    medium_questions = questions[questions_per_level:2*questions_per_level]
    advanced_questions = questions[2*questions_per_level:]

    skill_data = {
        "skill": skill_name,
        "description": f"Comprehensive skill in {skill_name}",
        "job_roles": job_roles,
        "questions": {
            "easy": easy_questions,
            "medium": medium_questions,
            "advanced": advanced_questions
        }
    }

    # Sanitize filename
    filename = f"data/skills/{sanitize_filename(skill_name)}.json"

    # Write to file
    with open(filename, 'w') as f:
        json.dump(skill_data, f, indent=2)

    print(f"Created skill file: {filename}")
    return filename

# Main function to expand datasets
def expand_datasets():
    print("Loading job roles...")
    all_job_roles = load_job_roles()
    print(f"Total job roles: {len(all_job_roles)}")

    # For testing, let's just use the first 3 roles
    test_roles = all_job_roles[:3]
    print(f"Using first 3 roles for testing: {test_roles}")

    # For each job role, generate 5 skills (instead of 400)
    skills_per_role = 5
    print(f"Generating {skills_per_role} skills for each of the {len(test_roles)} test roles...")

    # Track created skills to avoid duplicates
    created_skills = set()
    skill_to_roles = defaultdict(list)

    # Generate skills for each role
    for idx, role in enumerate(test_roles):
        print(f"Processing role {idx+1}/{len(test_roles)}: {role}")
        skills = generate_skills_for_role(role, skills_per_role)

        for skill in skills:
            # Add role to the skill's role list
            skill_to_roles[skill].append(role)

    # Create skill files
    total_skills = len(skill_to_roles)
    print(f"Creating {total_skills} unique skill files...")

    created_count = 0
    for skill, roles in skill_to_roles.items():
        try:
            create_skill_file(skill, roles)
            created_count += 1
        except Exception as e:
            print(f"Error creating skill file for {skill}: {e}")

    print(f"Finished creating {created_count} skill files.")

if __name__ == "__main__":
    expand_datasets()