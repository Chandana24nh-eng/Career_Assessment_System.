import json
import os
import re
from collections import defaultdict

def generate_technical_datasets():
    # Read the technical job roles and skills mapping
    with open('data/job_roles/technical.json', 'r') as f:
        tech_data = json.load(f)

    # Get the skills mapping
    skills_mapping = tech_data['skillsMapping']

    # Get existing datasets to avoid duplicates
    existing_datasets = set()
    datasets_dir = 'datasets/technical'
    if os.path.exists(datasets_dir):
        for filename in os.listdir(datasets_dir):
            if filename.endswith('.json'):
                role_name = filename.replace('.json', '')
                existing_datasets.add(role_name)

    # Generate datasets for each job role
    for job_role, skills in skills_mapping.items():
        # Clean the job role name for file naming
        clean_role_name = re.sub(r'[^\w\s-]', '', job_role.lower())
        clean_role_name = re.sub(r'[-\s]+', '_', clean_role_name).strip('_')

        # Skip if dataset already exists
        if clean_role_name in existing_datasets:
            print(f"Dataset for {job_role} already exists. Skipping...")
            continue

        # Generate questions for each skill
        questions = {
            "easy": [],
            "medium": [],
            "advanced": []
        }

        # Generate 30 questions per skill level (10 per skill for 3 skills)
        skill_count = min(3, len(skills))  # Use up to 3 skills
        questions_per_skill = 10

        for level in ["easy", "medium", "advanced"]:
            for i, skill in enumerate(skills[:skill_count]):
                for q_num in range(1, questions_per_skill + 1):
                    question_id = f"{clean_role_name}-{level}-{i*questions_per_skill + q_num}"
                    if level == "easy":
                        question = f"Explain a basic concept or principle of {skill} that is essential for a {job_role}."
                    elif level == "medium":
                        question = f"Describe a challenging problem you encountered while working with {skill} in your role as a {job_role} and how you solved it."
                    else:  # advanced
                        question = f"Share an example of how you've leveraged {skill} to optimize processes or drive innovation in your role as a {job_role}. What was the impact?"

                    questions[level].append({
                        "id": question_id,
                        "question": question,
                        "skill": skill
                    })

        # Create the dataset structure
        dataset = {
            "job_role": job_role,
            "skills": skills[:skill_count],
            "questions": questions
        }

        # Save to file
        filename = f"{datasets_dir}/{clean_role_name}.json"
        with open(filename, 'w') as f:
            json.dump(dataset, f, indent=2)

        print(f"Generated dataset for {job_role} with {sum(len(q) for q in questions.values())} questions")

if __name__ == "__main__":
    generate_technical_datasets()
    print("Technical job role datasets generation completed!")