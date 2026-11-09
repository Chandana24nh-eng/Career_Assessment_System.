import json
import os
import random
import re
from collections import defaultdict

def sanitize_filename(name):
    """Sanitize filename by replacing non-alphanumeric characters with underscores"""
    sanitized = re.sub(r'[^a-zA-Z0-9_]', '_', name.lower())
    sanitized = re.sub(r'_+', '_', sanitized)
    sanitized = sanitized.strip('_')
    return sanitized

def load_skill_data(skill_name):
    """Load skill data from the skills directory"""
    skills_dir = 'data/skills'
    filename = f"{sanitize_filename(skill_name)}.json"
    filepath = os.path.join(skills_dir, filename)

    if os.path.exists(filepath):
        with open(filepath, 'r') as f:
            return json.load(f)
    else:
        print(f"Warning: Skill file not found: {filepath}")
        return None

def convert_question_format(question, level):
    """Convert question format to match final dataset requirements"""
    # Add question_type field
    if level == 'easy':
        # Convert to MCQ format
        converted = {
            "id": question.get("id", f"{sanitize_filename(question.get('skill', 'unknown'))}-{level}-{random.randint(1000, 9999)}"),
            "question": question.get("question", ""),
            "question_type": "mcq",
            "options": question.get("options", [
                "Option A: Sample answer",
                "Option B: Sample answer",
                "Option C: Sample answer",
                "Option D: Sample answer"
            ]),
            "correct_answer": question.get("correct_answer", "A"),
            "skill": question.get("skill", ""),
            "level": level
        }
    elif level == 'medium':
        # Convert to text or voice format
        converted = {
            "id": question.get("id", f"{sanitize_filename(question.get('skill', 'unknown'))}-{level}-{random.randint(1000, 9999)}"),
            "question": question.get("question", ""),
            "question_type": question.get("type", "text"),
            "skill": question.get("skill", ""),
            "level": level
        }

        # Add expected keywords or pattern for text/voice questions
        if "expected_keywords" in question:
            converted["expected_keywords"] = question["expected_keywords"]
        elif "expected_answer_pattern" in question:
            converted["expected_answer_pattern"] = question["expected_answer_pattern"]
        else:
            converted["expected_keywords"] = [question.get("skill", "").lower(), "implementation", "best practices"]
    else:  # advanced
        # Convert to coding, text, or voice format
        converted = {
            "id": question.get("id", f"{sanitize_filename(question.get('skill', 'unknown'))}-{level}-{random.randint(1000, 9999)}"),
            "question": question.get("question", ""),
            "question_type": question.get("type", "text"),
            "skill": question.get("skill", ""),
            "level": level,
            "evaluation_type": question.get("evaluation_type", "NLP+logic")
        }

        # Add coding template for coding questions
        if question.get("type") == "coding" and "template" in question:
            converted["template"] = question["template"]

    return converted

def create_final_dataset(skill_name, category):
    """Create a final dataset for a skill"""
    # Load the skill data
    skill_data = load_skill_data(skill_name)
    if not skill_data:
        return None

    # Create the final dataset structure
    final_dataset = {
        "skill": skill_name,
        "category": category,
        "description": skill_data.get("description", f"Comprehensive skill in {skill_name}"),
        "job_roles": skill_data.get("job_roles", []),
        "questions": {
            "easy": [],
            "medium": [],
            "advanced": []
        }
    }

    # Convert questions for each level
    original_questions = skill_data.get("questions", {})

    for level in ["easy", "medium", "advanced"]:
        questions = original_questions.get(level, [])
        converted_questions = []

        for question in questions:
            converted = convert_question_format(question, level)
            converted_questions.append(converted)

        # If we don't have enough questions, generate some sample ones
        if len(converted_questions) < 30:
            print(f"Warning: Only {len(converted_questions)} questions found for {skill_name} {level} level. Generating samples...")
            while len(converted_questions) < 30:
                sample_question = generate_sample_question(skill_name, level)
                converted_questions.append(sample_question)

        final_dataset["questions"][level] = converted_questions

    return final_dataset

def generate_sample_question(skill_name, level):
    """Generate a sample question for a skill and level"""
    if level == "easy":
        question = {
            "id": f"{sanitize_filename(skill_name)}-{level}-{random.randint(1000, 9999)}",
            "question": f"What is a key concept in {skill_name}?",
            "question_type": "mcq",
            "options": [
                f"Option A: Fundamental principle of {skill_name}",
                f"Option B: Advanced technique in {skill_name}",
                f"Option C: Outdated method in {skill_name}",
                f"Option D: Alternative approach in {skill_name}"
            ],
            "correct_answer": "A",
            "skill": skill_name,
            "level": level
        }
    elif level == "medium":
        question = {
            "id": f"{sanitize_filename(skill_name)}-{level}-{random.randint(1000, 9999)}",
            "question": f"Describe how you would apply {skill_name} in a real-world scenario.",
            "question_type": "text",
            "skill": skill_name,
            "level": level,
            "expected_keywords": [skill_name.lower(), "application", "scenario"]
        }
    else:  # advanced
        question = {
            "id": f"{sanitize_filename(skill_name)}-{level}-{random.randint(1000, 9999)}",
            "question": f"Explain how you would optimize or innovate with {skill_name} in a complex situation.",
            "question_type": "text",
            "skill": skill_name,
            "level": level,
            "evaluation_type": "NLP+logic"
        }

    return question

def save_final_dataset(dataset, category):
    """Save the final dataset to the appropriate directory"""
    if not dataset:
        return False

    skill_name = dataset["skill"]
    filename = f"expanded_{sanitize_filename(skill_name)}.json"

    # Create directory if it doesn't exist
    output_dir = os.path.join("data", "final_datasets", "skill_datasets", category)
    os.makedirs(output_dir, exist_ok=True)

    filepath = os.path.join(output_dir, filename)

    with open(filepath, 'w') as f:
        json.dump(dataset, f, indent=2)

    print(f"Created final dataset: {filepath}")
    return True

def main():
    """Main function to generate final skill datasets"""
    print("Generating final skill datasets...")

    # Skills for Director of Business role
    director_skills = {
        "Communication": "non-technical",
        "Leadership": "non-technical",
        "Problem Solving": "non-technical",
        "Project Management": "non-technical"
    }

    # Technical skills
    technical_skills = {
        "Python": "technical",
        "Java": "technical",
        "JavaScript": "technical",
        "C++": "technical",
        "C": "technical",
        "Go": "technical",
        "Rust": "technical",
        "SQL": "technical",
        "React": "technical",
        "Angular": "technical",
        "Vue.js": "technical",
        "Node.js": "technical",
        "Docker": "technical",
        "Kubernetes": "technical",
        "AWS": "technical",
        "Azure": "technical",
        "GCP": "technical"
    }

    # Process non-technical skills
    for skill_name, category in director_skills.items():
        print(f"\nProcessing {skill_name}...")

        # Create final dataset
        final_dataset = create_final_dataset(skill_name, category)

        if final_dataset:
            # Save the dataset
            if save_final_dataset(final_dataset, category):
                print(f"✅ Successfully created final dataset for {skill_name}")
            else:
                print(f"❌ Failed to save final dataset for {skill_name}")
        else:
            print(f"❌ Failed to create final dataset for {skill_name}")

    # Process technical skills
    for skill_name, category in technical_skills.items():
        print(f"\nProcessing {skill_name}...")

        # Create final dataset
        final_dataset = create_final_dataset(skill_name, category)

        if final_dataset:
            # Save the dataset
            if save_final_dataset(final_dataset, category):
                print(f"✅ Successfully created final dataset for {skill_name}")
            else:
                print(f"❌ Failed to save final dataset for {skill_name}")
        else:
            print(f"❌ Failed to create final dataset for {skill_name}")

    print("\n🎉 Final skill dataset generation completed!")

if __name__ == "__main__":
    main()