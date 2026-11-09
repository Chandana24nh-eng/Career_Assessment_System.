import json
import os
from collections import defaultdict

def generate_non_technical_datasets():
    # Read the non-technical job roles and skills mapping
    with open('data/job_roles/non_technical.json', 'r') as f:
        non_tech_data = json.load(f)

    # Get the skills mapping
    skills_mapping = non_tech_data['skillsMapping']

    # Get existing datasets to avoid duplicates
    existing_datasets = set()
    datasets_dir = 'datasets/nontechnical'
    if os.path.exists(datasets_dir):
        for filename in os.listdir(datasets_dir):
            if filename.endswith('.json'):
                role_name = filename.replace('.json', '')
                existing_datasets.add(role_name)

    # Generate datasets for each job role
    for job_role, skills in skills_mapping.items():
        # Clean the job role name for file naming
        clean_role_name = job_role.lower().replace(' ', '_').replace('&', 'and').strip()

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
                        question = f"Tell me about a time when you demonstrated {skill} in your role as a {job_role}."
                    elif level == "medium":
                        question = f"Describe a situation where your {skill} skills were challenged in your role as a {job_role}. How did you handle it?"
                    else:  # advanced
                        question = f"Share an example of how you've leveraged {skill} to drive significant results in your role as a {job_role}. What was the impact?"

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
    generate_non_technical_datasets()
    print("Non-technical job role datasets generation completed!")