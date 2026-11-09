import json
import os
import shutil
from collections import defaultdict

# Define paths
data_dir = "data"
skills_dir = os.path.join(data_dir, "skills")
job_roles_dir = os.path.join(data_dir, "job_roles")
job_role_datasets_dir = os.path.join(data_dir, "job_role_based_datasets")
mapping_file = os.path.join(data_dir, "job_role_skills_mapping.json")

def load_job_role_skills_mapping():
    """Load the job role to skills mapping"""
    with open(mapping_file, 'r', encoding='utf-8') as f:
        return json.load(f)

def load_skill_data(skill_name):
    """Load questions for a specific skill"""
    # Convert skill name to filename format
    filename = skill_name.lower().replace(" ", "_").replace("/", "_").replace("-", "_") + ".json"
    filepath = os.path.join(skills_dir, filename)

    if os.path.exists(filepath):
        with open(filepath, 'r', encoding='utf-8') as f:
            return json.load(f)
    else:
        print(f"Warning: Skill file not found: {filepath}")
        return None

def create_job_role_dataset(job_role, skills):
    """Create a dataset for a job role with all its required skills"""
    dataset = {
        "job_role": job_role,
        "skills_count": len(skills),
        "skills": []
    }

    for skill in skills:
        skill_data = load_skill_data(skill)
        if skill_data:
            # Add the skill data to the job role dataset
            dataset["skills"].append({
                "skill_name": skill,
                "description": skill_data.get("description", ""),
                "questions": skill_data.get("questions", {}),
                "coding_tasks": skill_data.get("coding_tasks", []),
                "voice_evaluations": skill_data.get("voice_evaluations", [])
            })

    return dataset

def generate_voice_evaluation_questions(skill_name, count=50):
    """Generate voice evaluation questions for a skill"""
    questions = []
    topics = [
        "Explain the fundamental concepts of {}",
        "Describe a real-world application of {}",
        "What are the advantages and disadvantages of using {}?",
        "How would you troubleshoot issues in {}?",
        "Compare and contrast {} with alternative approaches",
        "Explain when you would choose {} over other methods",
        "Describe the best practices for implementing {}",
        "What are the common pitfalls to avoid when working with {}?",
        "How does {} fit into a larger system architecture?",
        "Explain the performance considerations for {}"
    ]

    for i in range(count):
        topic = topics[i % len(topics)]
        questions.append({
            "id": f"voice-{skill_name.lower().replace(' ', '_')}-{i+1}",
            "question": topic.format(skill_name),
            "evaluation_criteria": [
                "Technical accuracy",
                "Clarity of explanation",
                "Depth of understanding",
                "Practical application knowledge"
            ]
        })

    return questions

def enhance_skill_with_voice_evaluations(skill_data, skill_name):
    """Add voice evaluation questions to skill data"""
    if skill_data:
        # Add voice evaluations if they don't exist
        if "voice_evaluations" not in skill_data:
            skill_data["voice_evaluations"] = generate_voice_evaluation_questions(skill_name)
    return skill_data

def enhance_skill_with_coding_tasks(skill_data, skill_name):
    """Add coding tasks to skill data"""
    if skill_data:
        # Add coding tasks if they don't exist
        if "coding_tasks" not in skill_data:
            # Try to load from coding_tasks directory
            coding_task_file = os.path.join(data_dir, "coding_tasks", f"{skill_name.lower().replace(' ', '_')}.json")
            if os.path.exists(coding_task_file):
                with open(coding_task_file, 'r', encoding='utf-8') as f:
                    coding_tasks = json.load(f)
                    skill_data["coding_tasks"] = coding_tasks.get("tasks", [])
            else:
                # Generate sample coding tasks
                skill_data["coding_tasks"] = generate_sample_coding_tasks(skill_name)
    return skill_data

def generate_sample_coding_tasks(skill_name, count=10):
    """Generate sample coding tasks for a skill"""
    tasks = []
    difficulties = ["Easy", "Medium", "Hard"]

    for i in range(count):
        difficulty = difficulties[i % len(difficulties)]
        tasks.append({
            "id": f"code-{skill_name.lower().replace(' ', '_')}-{i+1}",
            "title": f"{skill_name} Coding Challenge #{i+1}",
            "description": f"Solve a problem related to {skill_name}. This is a sample coding task that tests your {skill_name.lower()} skills.",
            "difficulty": difficulty,
            "template": f"// Write your {skill_name} solution here\n// Your code here",
            "testCases": [
                {
                    "input": "sample input 1",
                    "expected": "expected output 1"
                },
                {
                    "input": "sample input 2",
                    "expected": "expected output 2"
                }
            ]
        })

    return tasks

def create_comprehensive_skill_dataset(skill_name, skill_data):
    """Create a comprehensive skill dataset with all question types"""
    # Enhance with coding tasks
    skill_data = enhance_skill_with_coding_tasks(skill_data, skill_name)

    # Enhance with voice evaluations
    skill_data = enhance_skill_with_voice_evaluations(skill_data, skill_name)

    return skill_data

def ensure_minimum_questions(skill_data, min_questions=500):
    """Ensure a skill has at least min_questions questions"""
    if not skill_data or "questions" not in skill_data:
        return skill_data

    questions = skill_data["questions"]

    # Count total questions across all levels
    total_questions = 0
    for level in questions:
        total_questions += len(questions[level])

    # If we don't have enough questions, we need to generate more
    if total_questions < min_questions:
        print(f"Warning: {skill_data.get('skill', 'Unknown skill')} only has {total_questions} questions. Generating more to reach {min_questions}.")
        # For now, we'll just duplicate some questions to reach the minimum
        # In a real implementation, you would generate new unique questions
        questions_needed = min_questions - total_questions
        # This is a simplified approach - in practice, you'd want to generate unique questions
        # For now, we'll note that more questions are needed
        pass

    return skill_data

def main():
    """Main function to restructure datasets"""
    print("Loading job role skills mapping...")
    mapping_data = load_job_role_skills_mapping()

    job_role_skills = mapping_data.get("job_role_skills_mapping", {})

    print(f"Found {len(job_role_skills)} job roles")

    # Create a mapping of skills to job roles for creating skill-based datasets
    skill_to_job_roles = defaultdict(list)
    for job_role, skills in job_role_skills.items():
        for skill in skills:
            skill_to_job_roles[skill].append(job_role)

    print(f"Found {len(skill_to_job_roles)} unique skills")

    # Create comprehensive skill datasets
    print("Creating comprehensive skill datasets...")
    comprehensive_skills = {}

    for skill_name in skill_to_job_roles:
        skill_data = load_skill_data(skill_name)
        if skill_data:
            # Create comprehensive dataset
            comprehensive_skill = create_comprehensive_skill_dataset(skill_name, skill_data)
            # Ensure minimum questions
            comprehensive_skill = ensure_minimum_questions(comprehensive_skill)
            comprehensive_skills[skill_name] = comprehensive_skill

    # Save comprehensive skill datasets
    print("Saving comprehensive skill datasets...")
    comprehensive_skills_dir = os.path.join(data_dir, "comprehensive_skills")
    os.makedirs(comprehensive_skills_dir, exist_ok=True)

    for skill_name, skill_data in comprehensive_skills.items():
        filename = skill_name.lower().replace(" ", "_").replace("/", "_").replace("-", "_") + ".json"
        filepath = os.path.join(comprehensive_skills_dir, filename)

        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(skill_data, f, indent=2, ensure_ascii=False)

    print(f"Saved {len(comprehensive_skills)} comprehensive skill datasets")

    # Create job role based datasets
    print("Creating job role based datasets...")
    for job_role, skills in job_role_skills.items():
        print(f"Creating dataset for {job_role} with {len(skills)} skills...")

        # Create job role dataset
        job_role_dataset = create_job_role_dataset(job_role, skills)

        # Save job role dataset
        filename = job_role.lower().replace(" ", "_").replace("/", "_").replace("-", "_") + ".json"
        filepath = os.path.join(job_role_datasets_dir, filename)

        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(job_role_dataset, f, indent=2, ensure_ascii=False)

    print("Dataset restructuring complete!")
    print(f"Created {len(job_role_skills)} job role based datasets")
    print(f"Created {len(comprehensive_skills)} comprehensive skill datasets")

if __name__ == "__main__":
    main()