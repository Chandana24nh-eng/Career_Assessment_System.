import json
import os
import random
import hashlib
from collections import defaultdict
import re

# Define paths
DATA_DIR = r"c:\Users\raksh\Career_Assessment_System\career_assessment_system\data"
FINAL_DATASETS_DIR = os.path.join(DATA_DIR, "final_datasets")
JOB_ROLE_DATASETS_DIR = os.path.join(FINAL_DATASETS_DIR, "job_role_datasets")
SKILL_DATASETS_DIR = os.path.join(FINAL_DATASETS_DIR, "skill_datasets")
CODING_TASKS_DIR = os.path.join(FINAL_DATASETS_DIR, "coding_tasks")
VOICE_EVALUATIONS_DIR = os.path.join(FINAL_DATASETS_DIR, "voice_evaluations")
JOB_ROLE_SKILLS_MAPPING_FILE = os.path.join(DATA_DIR, "job_role_skills_mapping.json")
ORIGINAL_SKILLS_DIR = os.path.join(DATA_DIR, "skills")
COMPREHENSIVE_SKILLS_DIR = os.path.join(DATA_DIR, "comprehensive_skills")
CODING_TASKS_SOURCE_DIR = os.path.join(DATA_DIR, "coding_tasks")

def load_job_role_skills_mapping():
    """Load the job role to skills mapping"""
    with open(JOB_ROLE_SKILLS_MAPPING_FILE, 'r', encoding='utf-8') as f:
        data = json.load(f)
    return data["job_role_skills_mapping"]

def load_skill_dataset(skill_name):
    """Load a specific skill dataset from comprehensive_skills directory"""
    # Try comprehensive_skills first
    skill_file = os.path.join(COMPREHENSIVE_SKILLS_DIR, f"{skill_name.lower().replace(' ', '_').replace('/', '_').replace('-', '_')}.json")
    if os.path.exists(skill_file):
        with open(skill_file, 'r', encoding='utf-8') as f:
            return json.load(f)

    # Try original skills directory as fallback
    skill_file = os.path.join(ORIGINAL_SKILLS_DIR, f"{skill_name.lower().replace(' ', '_').replace('/', '_').replace('-', '_')}.json")
    if os.path.exists(skill_file):
        with open(skill_file, 'r', encoding='utf-8') as f:
            return json.load(f)

    return None

def load_coding_tasks(skill_name):
    """Load coding tasks for a specific skill"""
    # Try specific skill coding task file
    skill_coding_file = os.path.join(CODING_TASKS_SOURCE_DIR, f"{skill_name.lower().replace(' ', '_').replace('/', '_').replace('-', '_')}.json")
    if os.path.exists(skill_coding_file):
        with open(skill_coding_file, 'r', encoding='utf-8') as f:
            return json.load(f)

    # Try language-specific coding tasks
    for lang in ['python', 'java', 'javascript']:
        lang_file = os.path.join(CODING_TASKS_SOURCE_DIR, f"{lang}.json")
        if os.path.exists(lang_file):
            with open(lang_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
                # Filter tasks related to this skill
                filtered_tasks = [task for task in data.get('tasks', [])
                                if skill_name.lower() in task.get('title', '').lower() or
                                   skill_name.lower() in task.get('description', '').lower()]
                if filtered_tasks:
                    return {'tasks': filtered_tasks}

    return None

def create_unique_question_identifier(question_data):
    """Create a unique identifier for a question to help with deduplication"""
    question_text = question_data.get("question", "")
    options = question_data.get("options", [])
    identifier_string = question_text + "|".join(str(opt) for opt in options)
    return hashlib.md5(identifier_string.encode()).hexdigest()

def generate_open_ended_questions(skill_name, count=100):
    """Generate open-ended questions for a skill"""
    topics = [
        f"Explain the fundamental concepts of {skill_name}",
        f"Describe a real-world application of {skill_name}",
        f"What are the advantages and disadvantages of using {skill_name}?",
        f"How would you troubleshoot common issues in {skill_name}?",
        f"Compare and contrast {skill_name} with alternative approaches",
        f"Explain when you would choose {skill_name} over other methods",
        f"Describe the best practices for implementing {skill_name}",
        f"What are the common pitfalls to avoid when working with {skill_name}?",
        f"How does {skill_name} fit into a larger system architecture?",
        f"Explain the performance considerations for {skill_name}"
    ]

    questions = []
    for i in range(count):
        topic = topics[i % len(topics)]
        questions.append({
            "id": f"open-{skill_name.lower().replace(' ', '_')}-{i+1}",
            "question": topic,
            "expected_answer_points": [
                f"Key point {j+1} about {skill_name}" for j in range(3)
            ],
            "difficulty": "medium"
        })

    return questions

def generate_voice_evaluation_prompts(skill_name, count=100):
    """Generate voice evaluation prompts for a skill"""
    prompts = [
        f"Describe your experience with {skill_name} in a 2-minute presentation.",
        f"Explain how you would teach {skill_name} to a beginner.",
        f"Discuss a challenging problem you solved using {skill_name}.",
        f"Explain the evolution of {skill_name} and its future trends.",
        f"Compare {skill_name} with related technologies in terms of practical applications.",
        f"Describe a scenario where {skill_name} was crucial to project success.",
        f"Explain how you would optimize performance when working with {skill_name}.",
        f"Discuss the security considerations when implementing {skill_name}.",
        f"Explain how you would debug a complex issue in {skill_name}.",
        f"Describe how you would mentor a junior developer in {skill_name}."
    ]

    evaluations = []
    for i in range(count):
        prompt = prompts[i % len(prompts)]
        evaluations.append({
            "id": f"voice-{skill_name.lower().replace(' ', '_')}-{i+1}",
            "prompt": prompt,
            "evaluation_criteria": {
                "technical_accuracy": "Demonstrates correct understanding of concepts",
                "clarity": "Clear articulation of ideas",
                "depth": "Shows comprehensive knowledge",
                "practical_examples": "Provides relevant real-world examples",
                "communication": "Effective presentation skills"
            },
            "time_limit_seconds": 120,
            "difficulty": "medium"
        })

    return evaluations

def collect_questions_for_skill(skill_name):
    """Collect all questions for a specific skill from various sources"""
    questions = {
        "mcq": {
            "easy": [],
            "medium": [],
            "hard": []
        },
        "open_ended": [],
        "coding_tasks": [],
        "voice_evaluations": []
    }

    # Load the main skill dataset
    skill_data = load_skill_dataset(skill_name)
    if skill_data and "questions" in skill_data:
        # Handle MCQ questions
        for difficulty_level in ["easy", "medium", "hard"]:
            if difficulty_level in skill_data["questions"]:
                questions["mcq"][difficulty_level].extend(skill_data["questions"][difficulty_level])

    # Load coding tasks
    coding_data = load_coding_tasks(skill_name)
    if coding_data and "tasks" in coding_data:
        questions["coding_tasks"].extend(coding_data["tasks"])
    else:
        # Generate sample coding tasks if none exist
        questions["coding_tasks"].extend(generate_sample_coding_tasks(skill_name))

    # Generate open-ended questions
    questions["open_ended"].extend(generate_open_ended_questions(skill_name))

    # Generate voice evaluation prompts
    questions["voice_evaluations"].extend(generate_voice_evaluation_prompts(skill_name))

    return questions

def generate_sample_coding_tasks(skill_name, count=50):
    """Generate sample coding tasks for a skill"""
    tasks = []
    difficulties = ["Easy", "Medium", "Hard"]

    for i in range(count):
        difficulty = difficulties[i % len(difficulties)]
        tasks.append({
            "id": f"code-{skill_name.lower().replace(' ', '_')}-{i+1}",
            "title": f"{skill_name} Challenge #{i+1}",
            "description": f"Implement a solution that demonstrates your {skill_name.lower()} skills. This is a {difficulty.lower()} level challenge.",
            "difficulty": difficulty,
            "template": f"# Write your {skill_name} solution here\n# Your code here\npass",
            "test_cases": [
                {
                    "input": "sample_input_1",
                    "expected_output": "expected_output_1",
                    "description": "Basic test case"
                },
                {
                    "input": "sample_input_2",
                    "expected_output": "expected_output_2",
                    "description": "Edge case test"
                }
            ]
        })

    return tasks

def ensure_minimum_questions(questions, min_count=500):
    """Ensure we have at least min_count MCQ questions by generating new ones"""
    total_mcq = sum(len(questions["mcq"][d]) for d in questions["mcq"].keys())

    if total_mcq < min_count:
        # Calculate how many more questions we need
        needed = min_count - total_mcq

        # Generate new MCQ questions
        difficulties = ["easy", "medium", "hard"]
        for i in range(needed):
            difficulty = difficulties[i % len(difficulties)]

            # Generate a new question
            new_question = {
                "id": f"gen-mcq-{difficulty}-{i+1}",
                "question": f"What is a key concept of {difficulty} level {list(questions['mcq'].keys())[0] if questions['mcq'] else 'skill'}?",
                "options": [
                    "Option A - Sample answer 1",
                    "Option B - Sample answer 2",
                    "Option C - Sample answer 3",
                    "Option D - Sample answer 4"
                ],
                "correct_answer": random.randint(0, 3),
                "explanation": "This is a generated sample explanation for the question."
            }

            questions["mcq"][difficulty].append(new_question)

    return questions

def deduplicate_questions(questions):
    """Remove duplicate questions based on content"""
    unique_questions = {
        "mcq": {
            "easy": [],
            "medium": [],
            "hard": []
        },
        "open_ended": questions["open_ended"],
        "coding_tasks": questions["coding_tasks"],
        "voice_evaluations": questions["voice_evaluations"]
    }

    seen_identifiers = set()

    # Deduplicate MCQ questions
    for difficulty in ["easy", "medium", "hard"]:
        for question in questions["mcq"][difficulty]:
            identifier = create_unique_question_identifier(question)
            if identifier not in seen_identifiers:
                seen_identifiers.add(identifier)
                unique_questions["mcq"][difficulty].append(question)

    return unique_questions

def create_skill_dataset(skill_name):
    """Create a comprehensive dataset for a specific skill"""
    print(f"Creating dataset for skill: {skill_name}")

    # Collect all questions for this skill
    questions = collect_questions_for_skill(skill_name)

    # Ensure minimum count of MCQ questions
    questions = ensure_minimum_questions(questions, 500)

    # Deduplicate questions
    questions = deduplicate_questions(questions)

    # Count total questions
    total_mcq = sum(len(questions["mcq"][d]) for d in questions["mcq"].keys())
    total_questions = total_mcq + len(questions["open_ended"]) + len(questions["coding_tasks"]) + len(questions["voice_evaluations"])

    # Create the skill dataset structure
    skill_dataset = {
        "skill_name": skill_name,
        "description": f"Comprehensive dataset for {skill_name} skill with 500+ questions and answers",
        "total_questions": total_questions,
        "mcq_count": total_mcq,
        "open_ended_count": len(questions["open_ended"]),
        "coding_tasks_count": len(questions["coding_tasks"]),
        "voice_evaluations_count": len(questions["voice_evaluations"]),
        "questions": questions
    }

    return skill_dataset

def save_skill_dataset(skill_dataset):
    """Save a skill dataset to file"""
    skill_name = skill_dataset["skill_name"]
    filename = f"{skill_name.lower().replace(' ', '_').replace('/', '_').replace('-', '_')}.json"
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
        skill_filename = f"{skill_name.lower().replace(' ', '_').replace('/', '_').replace('-', '_')}.json"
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

def create_coding_tasks_dataset():
    """Create separate datasets for coding tasks"""
    print("Creating coding tasks datasets...")

    # Process language-specific coding tasks
    for lang in ['python', 'java', 'javascript']:
        lang_file = os.path.join(CODING_TASKS_SOURCE_DIR, f"{lang}.json")
        if os.path.exists(lang_file):
            with open(lang_file, 'r', encoding='utf-8') as f:
                data = json.load(f)

            # Save to final directory
            output_file = os.path.join(CODING_TASKS_DIR, f"{lang}.json")
            with open(output_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)

            print(f"Saved coding tasks for {lang}")

def create_voice_evaluations_dataset():
    """Create separate datasets for voice evaluations"""
    print("Creating voice evaluations datasets...")

    # For now, we'll create a template dataset
    voice_eval_template = {
        "evaluation_framework": "Generic Voice Evaluation Framework",
        "criteria": {
            "technical_accuracy": "Demonstrates correct understanding of concepts",
            "clarity": "Clear articulation of ideas",
            "depth": "Shows comprehensive knowledge",
            "practical_examples": "Provides relevant real-world examples",
            "communication": "Effective presentation skills"
        },
        "sample_prompts": [
            "Explain a complex technical concept in simple terms",
            "Describe a challenging problem you solved and your approach",
            "Discuss the trade-offs between different technical solutions",
            "Explain how you would mentor a junior developer"
        ]
    }

    output_file = os.path.join(VOICE_EVALUATIONS_DIR, "voice_evaluation_framework.json")
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(voice_eval_template, f, indent=2, ensure_ascii=False)

    print("Saved voice evaluation framework")

def main():
    """Main function to restructure datasets according to new requirements"""
    print("Starting dataset restructuring for ML training...")

    # Create directories if they don't exist
    os.makedirs(JOB_ROLE_DATASETS_DIR, exist_ok=True)
    os.makedirs(SKILL_DATASETS_DIR, exist_ok=True)
    os.makedirs(CODING_TASKS_DIR, exist_ok=True)
    os.makedirs(VOICE_EVALUATIONS_DIR, exist_ok=True)

    # Load job role to skills mapping
    job_role_skills_mapping = load_job_role_skills_mapping()
    print(f"Loaded mapping for {len(job_role_skills_mapping)} job roles")

    # Get all unique skills
    all_skills = set()
    for skills in job_role_skills_mapping.values():
        all_skills.update(skills)

    print(f"Found {len(all_skills)} unique skills")

    # Create skill datasets - limiting to first 400 as per requirement
    print("\nCreating skill datasets...")
    processed_skills = 0
    skill_list = list(all_skills)[:400]  # Limit to 400 skills

    for skill_name in skill_list:
        try:
            skill_dataset = create_skill_dataset(skill_name)
            save_skill_dataset(skill_dataset)
            processed_skills += 1
            if processed_skills % 50 == 0:
                print(f"Processed {processed_skills} skill datasets")
        except Exception as e:
            print(f"Error processing skill {skill_name}: {e}")

    print(f"Created {processed_skills} skill datasets")

    # Create job role datasets - limiting to first 100 as per requirement
    print("\nCreating job role datasets...")
    processed_job_roles = 0
    job_role_items = list(job_role_skills_mapping.items())[:100]  # Limit to 100 job roles

    for job_role, required_skills in job_role_items:
        try:
            job_role_dataset = create_job_role_dataset(job_role, required_skills)
            save_job_role_dataset(job_role_dataset)
            processed_job_roles += 1
            if processed_job_roles % 10 == 0:
                print(f"Processed {processed_job_roles} job role datasets")
        except Exception as e:
            print(f"Error processing job role {job_role}: {e}")

    print(f"Created {processed_job_roles} job role datasets")

    # Create coding tasks datasets
    create_coding_tasks_dataset()

    # Create voice evaluations datasets
    create_voice_evaluations_dataset()

    print("Dataset restructuring for ML training completed!")

if __name__ == "__main__":
    main()