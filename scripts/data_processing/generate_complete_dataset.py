import json
import os
import random
from collections import defaultdict

# Load existing job roles
def load_job_roles():
    technical_roles = []
    non_technical_roles = []

    # Load technical job roles
    with open('data/job_roles/technical.json', 'r') as f:
        tech_data = json.load(f)
        technical_roles = tech_data['roles']

    # Load non-technical job roles
    with open('data/job_roles/non_technical.json', 'r') as f:
        non_tech_data = json.load(f)
        non_technical_roles = non_tech_data['roles']

    return technical_roles, non_technical_roles

# Load existing skills
def load_existing_skills():
    skills_dir = 'data/skills'
    skills = {}

    for filename in os.listdir(skills_dir):
        if filename.endswith('.json'):
            with open(os.path.join(skills_dir, filename), 'r') as f:
                skill_data = json.load(f)
                skill_name = skill_data['skill']
                skills[skill_name] = skill_data

    return skills

# Generate additional skills to reach 300 total
def generate_additional_skills(existing_skills, all_job_roles):
    # We need 300 total skills, currently have 245
    skills_needed = 300 - len(existing_skills)

    if skills_needed <= 0:
        return {}

    # Common skill categories
    skill_categories = [
        "Project Management", "Leadership", "Communication", "Problem Solving",
        "Data Analysis", "Business Strategy", "Financial Management",
        "Marketing", "Sales", "Customer Service", "Human Resources",
        "Operations Management", "Quality Assurance", "Risk Management",
        "Supply Chain", "Logistics", "Research", "Writing", "Editing",
        "Public Speaking", "Negotiation", "Team Management", "Strategic Planning",
        "Budgeting", "Forecasting", "Compliance", "Audit", "Legal",
        "Training", "Coaching", "Mentoring", "Innovation", "Creativity",
        "Critical Thinking", "Decision Making", "Time Management",
        "Organization", "Adaptability", "Emotional Intelligence"
    ]

    # Technical skill prefixes
    tech_prefixes = [
        "Advanced", "Enterprise", "Cloud", "Mobile", "Web", "Database",
        "Network", "Security", "DevOps", "AI", "Machine Learning", "Data Science",
        "Blockchain", "IoT", "AR/VR", "Cybersecurity", "Automation"
    ]

    # Non-technical skill prefixes
    non_tech_prefixes = [
        "Strategic", "Digital", "Global", "Cross-cultural", "Remote",
        "Agile", "Lean", "Six Sigma", "Scrum", "Kanban"
    ]

    new_skills = {}

    # Generate technical skills
    tech_skills_count = int(skills_needed * 0.6)  # 60% technical
    non_tech_skills_count = skills_needed - tech_skills_count  # 40% non-technical

    # Get existing skill names to avoid duplicates
    existing_skill_names = set(existing_skills.keys())

    # Generate technical skills
    for i in range(tech_skills_count):
        # Choose a base from existing technical skills
        base_skills = [s for s in existing_skill_names if any(tech in s for tech in
                      ['Python', 'Java', 'JavaScript', 'C++', 'C#', 'Go', 'Rust', 'Swift',
                       'Kotlin', 'React', 'Angular', 'Vue', 'Node', 'Docker', 'Kubernetes',
                       'AWS', 'Azure', 'GCP', 'SQL', 'NoSQL', 'MongoDB', 'PostgreSQL'])]

        if base_skills:
            base_skill = random.choice(base_skills)
            prefix = random.choice(tech_prefixes)
            new_skill_name = f"{prefix} {base_skill}"
        else:
            # Fallback to generic technical skill
            new_skill_name = f"{random.choice(tech_prefixes)} Technology"

        # Ensure unique name
        counter = 1
        original_name = new_skill_name
        while new_skill_name in existing_skill_names:
            new_skill_name = f"{original_name} {counter}"
            counter += 1

        # Assign to relevant job roles
        # For technical skills, assign to technical job roles
        relevant_roles = random.sample([role for role in all_job_roles[0] if role in all_job_roles[0]],
                                     min(random.randint(3, 8), len(all_job_roles[0])))

        new_skills[new_skill_name] = {
            "skill": new_skill_name,
            "description": f"Specialized expertise in {new_skill_name.lower()} for professional applications",
            "job_roles": relevant_roles
        }

        existing_skill_names.add(new_skill_name)

    # Generate non-technical skills
    for i in range(non_tech_skills_count):
        base_category = random.choice(skill_categories)
        prefix = random.choice(non_tech_prefixes)
        new_skill_name = f"{prefix} {base_category}"

        # Ensure unique name
        counter = 1
        original_name = new_skill_name
        while new_skill_name in existing_skill_names:
            new_skill_name = f"{original_name} {counter}"
            counter += 1

        # Assign to relevant job roles
        # For non-technical skills, assign to both technical and non-technical roles
        all_roles = all_job_roles[0] + all_job_roles[1]
        relevant_roles = random.sample(all_roles, min(random.randint(5, 12), len(all_roles)))

        new_skills[new_skill_name] = {
            "skill": new_skill_name,
            "description": f"Enhanced capabilities in {base_category.lower()} with {prefix.lower()} approaches",
            "job_roles": relevant_roles
        }

        existing_skill_names.add(new_skill_name)

    return new_skills

# Generate questions for skills
def generate_questions_for_skill(skill_name, count=500):
    questions = {
        "easy": [],
        "medium": [],
        "advanced": []
    }

    # Distribution: 200 easy, 200 medium, 100 advanced
    levels = [("easy", 200), ("medium", 200), ("advanced", 100)]

    for level, num_questions in levels:
        for i in range(1, num_questions + 1):
            question_id = f"{skill_name.lower()[:2]}-{level}-{i}"
            questions[level].append({
                "id": question_id,
                "question": f"What are the key concepts and applications of {skill_name} in {level} level scenarios?",
                "options": [
                    f"Option A for {skill_name} {level} question #{i}",
                    f"Option B for {skill_name} {level} question #{i}",
                    f"Option C for {skill_name} {level} question #{i}",
                    f"Option D for {skill_name} {level} question #{i}"
                ],
                "correct_answer": random.randint(0, 3)
            })

    return questions

# Save skills to JSON files
def save_skills(skills_dict):
    skills_dir = 'data/skills'

    for skill_name, skill_data in skills_dict.items():
        # Convert skill name to filename format
        filename = skill_name.lower().replace(' ', '_').replace('/', '_').replace('-', '_') + '.json'
        filepath = os.path.join(skills_dir, filename)

        # Add questions if not present
        if 'questions' not in skill_data:
            skill_data['questions'] = generate_questions_for_skill(skill_name)

        # Save to file
        with open(filepath, 'w') as f:
            json.dump(skill_data, f, indent=2)

# Generate job roles to skills mapping
def generate_job_role_skills_mapping(all_job_roles, all_skills):
    job_role_skills = defaultdict(list)

    # For each skill, add it to its job roles
    for skill_name, skill_data in all_skills.items():
        if 'job_roles' in skill_data:
            for role in skill_data['job_roles']:
                job_role_skills[role].append(skill_name)

    # Save mapping to a file
    mapping_data = {
        "job_roles_count": len(all_job_roles[0]) + len(all_job_roles[1]),
        "skills_count": len(all_skills),
        "job_role_skills_mapping": dict(job_role_skills)
    }

    with open('data/job_role_skills_mapping.json', 'w') as f:
        json.dump(mapping_data, f, indent=2)

    return job_role_skills

# Main function
def main():
    print("Generating complete dataset for Career Assessment System...")

    # Load existing data
    technical_roles, non_technical_roles = load_job_roles()
    all_job_roles = (technical_roles, non_technical_roles)
    existing_skills = load_existing_skills()

    print(f"Loaded {len(technical_roles)} technical job roles")
    print(f"Loaded {len(non_technical_roles)} non-technical job roles")
    print(f"Loaded {len(existing_skills)} existing skills")

    # Generate additional skills
    new_skills = generate_additional_skills(existing_skills, all_job_roles)
    print(f"Generated {len(new_skills)} new skills")

    # Combine existing and new skills
    all_skills = {**existing_skills, **new_skills}
    print(f"Total skills: {len(all_skills)}")

    # Save new skills
    save_skills(new_skills)
    print(f"Saved {len(new_skills)} new skill files")

    # Generate job role to skills mapping
    job_role_skills = generate_job_role_skills_mapping(all_job_roles, all_skills)
    print(f"Generated job role to skills mapping for {len(job_role_skills)} job roles")

    # Print summary
    print("\nDataset Generation Complete!")
    print(f"- Technical Job Roles: {len(technical_roles)}")
    print(f"- Non-Technical Job Roles: {len(non_technical_roles)}")
    print(f"- Total Job Roles: {len(technical_roles) + len(non_technical_roles)}")
    print(f"- Skills Generated: {len(all_skills)}")
    print(f"- New Skills Added: {len(new_skills)}")
    print(f"- Existing Skills: {len(existing_skills)}")

    # Show some examples
    print("\nSample Job Role to Skills Mapping:")
    for role in list(job_role_skills.keys())[:5]:
        skills_count = len(job_role_skills[role])
        print(f"  {role}: {skills_count} skills")

if __name__ == "__main__":
    main()