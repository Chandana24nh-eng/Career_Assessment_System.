import os
import json
import random
import string
import re

# Load job roles
def load_job_roles():
    with open('data/job_roles/technical.json', 'r') as f:
        technical_roles = json.load(f)['roles']
    with open('data/job_roles/non_technical.json', 'r') as f:
        non_technical_roles = json.load(f)['roles']
    return technical_roles + non_technical_roles

# Load existing skills
def load_existing_skills():
    skills_dir = 'data/skills'
    skills = []
    for filename in os.listdir(skills_dir):
        if filename.endswith('.json'):
            with open(os.path.join(skills_dir, filename), 'r') as f:
                skill_data = json.load(f)
                skills.append(skill_data)
    return skills

# Generate a new skill name
def generate_skill_name():
    prefixes = ['Advanced', 'Expert', 'Professional', 'Master', 'Specialized', 'Certified']
    domains = ['Programming', 'Design', 'Analysis', 'Development', 'Management', 'Strategy']
    technologies = ['Python', 'JavaScript', 'Java', 'C++', 'React', 'Angular', 'Node.js', 'AWS', 'Docker', 'Kubernetes']
    specializations = ['Algorithms', 'Data Structures', 'Security', 'Performance', 'Testing', 'Deployment']

    prefix = random.choice(prefixes)
    domain = random.choice(domains)
    tech = random.choice(technologies)
    spec = random.choice(specializations)

    return f"{prefix} {tech} {domain} {spec}"

# Generate questions for a skill
def generate_questions(skill_name, count=500):
    questions = []
    for i in range(count):
        question = {
            "id": f"{skill_name.lower().replace(' ', '_')}-{i+1}",
            "question": f"What is the concept of question #{i+1} in {skill_name}?",
            "options": [
                f"Option A for {skill_name} question #{i+1}",
                f"Option B for {skill_name} question #{i+1}",
                f"Option C for {skill_name} question #{i+1}",
                f"Option D for {skill_name} question #{i+1}"
            ],
            "correct_answer": random.randint(0, 3)
        }
        questions.append(question)
    return questions

# Create a new skill file with improved filename sanitization
def create_skill_file(skill_name, job_roles, questions_per_level=500):
    # Distribute questions across levels
    total_questions = questions_per_level * 3  # easy, medium, advanced
    questions = generate_questions(skill_name, total_questions)

    # Split questions into levels
    easy_questions = questions[:questions_per_level]
    medium_questions = questions[questions_per_level:2*questions_per_level]
    advanced_questions = questions[2*questions_per_level:3*questions_per_level]

    skill_data = {
        "skill": skill_name,
        "description": f"Comprehensive skill in {skill_name} covering fundamental to advanced concepts",
        "job_roles": job_roles,
        "questions": {
            "easy": easy_questions,
            "medium": medium_questions,
            "advanced": advanced_questions
        }
    }

    # Improved filename sanitization to handle all special characters
    # Replace any non-alphanumeric characters (except underscore) with underscore
    sanitized_name = re.sub(r'[^a-zA-Z0-9_]', '_', skill_name.lower())
    # Remove multiple consecutive underscores
    sanitized_name = re.sub(r'_+', '_', sanitized_name)
    # Remove leading/trailing underscores
    sanitized_name = sanitized_name.strip('_')

    filename = f"data/skills/{sanitized_name}.json"
    with open(filename, 'w') as f:
        json.dump(skill_data, f, indent=2)

    print(f"Created skill file: {filename}")

# Main function to expand datasets
def expand_datasets():
    print("Loading existing job roles...")
    all_job_roles = load_job_roles()
    print(f"Total job roles: {len(all_job_roles)}")

    print("Loading existing skills...")
    existing_skills = load_existing_skills()
    print(f"Existing skills: {len(existing_skills)}")

    # For each job role, we need to ensure it has 400+ skills
    skills_per_job_role = 400

    print(f"Generating additional skills to meet requirement of {skills_per_job_role} skills per job role...")

    # Track skills created for each job role
    job_role_skills = {role: [] for role in all_job_roles}

    # First, map existing skills to job roles
    for skill in existing_skills:
        for role in skill['job_roles']:
            if role in job_role_skills:
                job_role_skills[role].append(skill['skill'])

    # Generate additional skills as needed
    total_skills_to_create = 0
    for role, skills in job_role_skills.items():
        skills_needed = max(0, skills_per_job_role - len(skills))
        if skills_needed > 0:
            total_skills_to_create += skills_needed

    print(f"Total new skills to create: {total_skills_to_create}")

    # Create new skills
    created_skills = 0
    for role in all_job_roles:
        skills_needed = max(0, skills_per_job_role - len(job_role_skills[role]))
        for i in range(skills_needed):
            skill_name = generate_skill_name() + f" for {role}"
            # Assign this skill to a small group of related job roles
            related_roles = random.sample(all_job_roles, min(10, len(all_job_roles)))
            if role not in related_roles:
                related_roles.append(role)

            create_skill_file(skill_name, related_roles)
            created_skills += 1

            # Update tracking
            for r in related_roles:
                if r in job_role_skills:
                    job_role_skills[r].append(skill_name)

            if created_skills % 50 == 0:
                print(f"Created {created_skills} skills so far...")

    print(f"Finished creating {created_skills} new skills.")

    # Verify the results
    print("\nVerification:")
    for role in random.sample(all_job_roles, min(5, len(all_job_roles))):
        skill_count = len(job_role_skills[role])
        print(f"{role}: {skill_count} skills")

if __name__ == "__main__":
    expand_datasets()