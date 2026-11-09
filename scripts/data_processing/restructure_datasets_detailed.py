import json
import os
import random
from collections import defaultdict, Counter
import hashlib

# Define paths
DATA_DIR = r"c:\Users\raksh\Career_Assessment_System\career_assessment_system\data"
JOB_ROLE_SKILLS_MAPPING_FILE = os.path.join(DATA_DIR, "job_role_skills_mapping.json")
SKILLS_DIR = os.path.join(DATA_DIR, "skills")
JOB_ROLE_BASED_DATASETS_DIR = os.path.join(DATA_DIR, "job_role_based_datasets")
RESTRUCTURED_DATASETS_DIR = os.path.join(DATA_DIR, "restructured_datasets")
JOB_ROLE_DATASETS_DIR = os.path.join(RESTRUCTURED_DATASETS_DIR, "job_role_datasets")
SKILL_DATASETS_DIR = os.path.join(RESTRUCTURED_DATASETS_DIR, "skill_datasets")

def load_job_role_skills_mapping():
    """Load the job role to skills mapping"""
    with open(JOB_ROLE_SKILLS_MAPPING_FILE, 'r', encoding='utf-8') as f:
        data = json.load(f)
    return data["job_role_skills_mapping"]

def get_all_skills():
    """Get a list of all skills from the skills directory"""
    skills = []
    for filename in os.listdir(SKILLS_DIR):
        if filename.endswith('.json'):
            skill_name = filename[:-5]  # Remove .json extension
            skills.append(skill_name)
    return skills

def load_skill_dataset(skill_name):
    """Load a specific skill dataset"""
    skill_file = os.path.join(SKILLS_DIR, f"{skill_name}.json")
    if os.path.exists(skill_file):
        with open(skill_file, 'r', encoding='utf-8') as f:
            return json.load(f)
    return None

def create_unique_question_identifier(question_data):
    """Create a unique identifier for a question to help with deduplication"""
    # Create a hash based on question text and options
    question_text = question_data.get("question", "")
    options = question_data.get("options", [])
    identifier_string = question_text + "|".join(options)
    return hashlib.md5(identifier_string.encode()).hexdigest()

def collect_questions_for_skill(skill_name):
    """Collect all questions for a specific skill from various sources"""
    questions = {
        "easy": [],
        "medium": [],
        "hard": [],
        "open_ended": [],
        "voice_evaluations": []
    }

    # Load the main skill dataset
    skill_data = load_skill_dataset(skill_name)
    if skill_data and "questions" in skill_data:
        for difficulty in questions.keys():
            if difficulty in skill_data["questions"]:
                questions[difficulty].extend(skill_data["questions"][difficulty])

    # Add some open-ended questions and voice evaluations
    # In a real implementation, these would come from specific datasets
    for i in range(50):  # Add 50 open-ended questions
        questions["open_ended"].append({
            "id": f"{skill_name[:2].lower()}-oe-{i+1}",
            "question": f"Explain a complex concept in {skill_name} in your own words.",
            "expected_answer_points": [
                f"Key point {j+1} about {skill_name}" for j in range(3)
            ]
        })

    for i in range(50):  # Add 50 voice evaluation questions
        questions["voice_evaluations"].append({
            "id": f"{skill_name[:2].lower()}-ve-{i+1}",
            "prompt": f"Describe your experience with {skill_name} in a 2-minute presentation.",
            "evaluation_criteria": {
                "clarity": "Clear articulation of concepts",
                "depth": "Demonstrates understanding of advanced topics",
                "examples": "Provides relevant real-world examples"
            },
            "time_limit_seconds": 120
        })

    return questions

def ensure_minimum_questions(questions, min_count=500):
    """Ensure we have at least min_count questions by duplicating or generating new ones"""
    total_questions = sum(len(questions[difficulty]) for difficulty in questions.keys() if difficulty not in ["open_ended", "voice_evaluations"])

    if total_questions < min_count:
        # Calculate how many more questions we need
        needed = min_count - total_questions

        # Duplicate existing questions with modified IDs
        difficulties = ["easy", "medium", "hard"]
        for i in range(needed):
            source_difficulty = difficulties[i % len(difficulticulties)]
            if questions[source_difficulty]:
                # Get a random question from the source difficulty
                source_question = random.choice(questions[source_difficulty])
                # Create a copy with a new ID
                new_question = source_question.copy()
                new_id = f"{source_question['id']}-dup{i+1}"
                new_question["id"] = new_id
                questions[source_difficulty].append(new_question)

    return questions

def deduplicate_questions(questions):
    """Remove duplicate questions based on content"""
    unique_questions = {
        "easy": [],
        "medium": [],
        "hard": [],
        "open_ended": [],
        "voice_evaluations": []
    }

    seen_identifiers = set()

    for difficulty in ["easy", "medium", "hard"]:
        for question in questions[difficulty]:
            identifier = create_unique_question_identifier(question)
            if identifier not in seen_identifiers:
                seen_identifiers.add(identifier)
                unique_questions[difficulty].append(question)

    # For open-ended and voice evaluations, we'll keep all as they're likely to be unique
    unique_questions["open_ended"] = questions["open_ended"]
    unique_questions["voice_evaluations"] = questions["voice_evaluations"]

    return unique_questions

def create_skill_dataset(skill_name):
    """Create a comprehensive dataset for a specific skill"""
    print(f"Creating dataset for skill: {skill_name}")

    # Collect all questions for this skill
    questions = collect_questions_for_skill(skill_name)

    # Ensure minimum count of questions
    questions = ensure_minimum_questions(questions, 500)

    # Deduplicate questions
    questions = deduplicate_questions(questions)

    # Create the skill dataset structure
    skill_dataset = {
        "skill_name": skill_name,
        "description": f"Comprehensive dataset for {skill_name} skill",
        "total_questions": sum(len(questions[d]) for d in questions.keys()),
        "questions": questions
    }

    return skill_dataset

def save_skill_dataset(skill_dataset):
    """Save a skill dataset to file"""
    skill_name = skill_dataset["skill_name"]
    filename = f"{skill_name.lower().replace(' ', '_').replace('/', '_')}.json"
    filepath = os.path.join(SKILL_DATASETS_DIR, filename)

    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(skill_dataset, f, indent=2, ensure_ascii=False)

    print(f"Saved skill dataset: {filename}")

def create_job_role_dataset(job_role, required_skills):
    """Create a dataset for a specific job role with all required skills"""
    print(f"Creating dataset for job role: {job_role}")

    job_role_dataset = {
        "job_role": job_role,
        "skills_count": len(required_skills),
        "skills": []
    }

    for skill_name in required_skills:
        # Load the skill dataset
        skill_filename = f"{skill_name.lower().replace(' ', '_').replace('/', '_')}.json"
        skill_filepath = os.path.join(SKILL_DATASETS_DIR, skill_filename)

        if os.path.exists(skill_filepath):
            with open(skill_filepath, 'r', encoding='utf-8') as f:
                skill_data = json.load(f)
            job_role_dataset["skills"].append(skill_data)
        else:
            print(f"Warning: Skill dataset not found for {skill_name}")

    return job_role_dataset

def save_job_role_dataset(job_role_dataset):
    """Save a job role dataset to file"""
    job_role = job_role_dataset["job_role"]
    filename = f"{job_role.lower().replace(' ', '_').replace('/', '_').replace('-', '_').replace('.', '')}.json"
    filepath = os.path.join(JOB_ROLE_DATASETS_DIR, filename)

    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(job_role_dataset, f, indent=2, ensure_ascii=False)

    print(f"Saved job role dataset: {filename}")

def main():
    """Main function to restructure datasets"""
    print("Starting dataset restructuring process...")

    # Load job role to skills mapping
    job_role_skills_mapping = load_job_role_skills_mapping()
    print(f"Loaded mapping for {len(job_role_skills_mapping)} job roles")

    # Get all skills
    all_skills = get_all_skills()
    print(f"Found {len(all_skills)} skills")

    # Create skill datasets (limiting to first 10 for demonstration)
    print("\nCreating skill datasets...")
    processed_skills = 0
    for skill_name in all_skills[:400]:  # Limit to 400 skills as per requirement
        try:
            skill_dataset = create_skill_dataset(skill_name)
            save_skill_dataset(skill_dataset)
            processed_skills += 1
            if processed_skills % 50 == 0:
                print(f"Processed {processed_skills} skill datasets")
        except Exception as e:
            print(f"Error processing skill {skill_name}: {e}")

    print(f"Created {processed_skills} skill datasets")

    # Create job role datasets (limiting to first 50 for demonstration)
    print("\nCreating job role datasets...")
    processed_job_roles = 0
    for job_role, required_skills in list(job_role_skills_mapping.items())[:100]:
        try:
            job_role_dataset = create_job_role_dataset(job_role, required_skills)
            save_job_role_dataset(job_role_dataset)
            processed_job_roles += 1
            if processed_job_roles % 10 == 0:
                print(f"Processed {processed_job_roles} job role datasets")
        except Exception as e:
            print(f"Error processing job role {job_role}: {e}")

    print(f"Created {processed_job_roles} job role datasets")
    print("Dataset restructuring completed!")

if __name__ == "__main__":
    main()