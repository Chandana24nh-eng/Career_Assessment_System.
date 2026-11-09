#!/usr/bin/env python3
"""
Script to generate sum options based questions for skills datasets.
Sum options questions allow users to select multiple options and calculate a sum based on their selections.
"""

import json
import os
import random
from typing import List, Dict, Any

def generate_sum_options_question(
    question_id: str,
    question_text: str,
    options: List[Dict[str, Any]],
    correct_sum: int | None = None
) -> Dict[str, Any]:
    """py
    Generate a sum options based question.

    Args:
        question_id: Unique identifier for the question
        question_text: The question text
        options: List of options with 'text' and 'value' keys
        correct_sum: The correct sum (optional, for assessment questions)

    Returns:
        Dictionary representing the sum options question
    """
    return {
        "id": question_id,
        "question": question_text,
        "type": "sum-options",
        "options": options,
        "correct_sum": correct_sum
    }

def generate_skill_sum_options_questions(skill_name: str, level: str, count: int = 5) -> List[Dict[str, Any]]:
    """
    Generate sum options questions for a specific skill and level.

    Args:
        skill_name: Name of the skill
        level: Difficulty level (easy, medium, advanced)
        count: Number of questions to generate

    Returns:
        List of sum options questions
    """
    questions = []
    level_prefix = level[0]

    # Sample question templates for different skills
    question_templates = [
        f"How would you rate your {skill_name} skills in the following areas?",
        f"Which {skill_name} practices do you regularly use?",
        f"What {skill_name} tools are you proficient with?",
        f"Select all {skill_name} concepts you understand well.",
        f"Which {skill_name} methodologies have you applied?"
    ]

    # Sample options for different skills
    skill_options = {
        "JavaScript": [
            {"text": "DOM manipulation", "value": 5},
            {"text": "Asynchronous programming", "value": 10},
            {"text": "ES6+ features", "value": 8},
            {"text": "Frontend frameworks (React, Vue)", "value": 12},
            {"text": "Backend development (Node.js)", "value": 15},
            {"text": "Testing frameworks", "value": 7},
            {"text": "Build tools (Webpack, Vite)", "value": 6}
        ],
        "Python": [
            {"text": "Basic syntax and data structures", "value": 5},
            {"text": "Object-oriented programming", "value": 8},
            {"text": "Data analysis (Pandas, NumPy)", "value": 12},
            {"text": "Web development (Django, Flask)", "value": 10},
            {"text": "Machine learning (Scikit-learn)", "value": 15},
            {"text": "Testing (Pytest, Unittest)", "value": 7},
            {"text": "Automation and scripting", "value": 6}
        ],
        "Java": [
            {"text": "Core Java concepts", "value": 5},
            {"text": "Object-oriented programming", "value": 8},
            {"text": "Spring framework", "value": 12},
            {"text": "Database connectivity (JDBC)", "value": 7},
            {"text": "Multithreading and concurrency", "value": 10},
            {"text": "Testing (JUnit, TestNG)", "value": 6},
            {"text": "Microservices architecture", "value": 15}
        ]
    }

    # Get options for the skill or use generic options
    options = skill_options.get(skill_name, [
        {"text": "Basic concepts", "value": 5},
        {"text": "Intermediate skills", "value": 10},
        {"text": "Advanced techniques", "value": 15},
        {"text": "Best practices", "value": 8},
        {"text": "Industry standards", "value": 12},
        {"text": "Problem-solving", "value": 7},
        {"text": "Project implementation", "value": 14}
    ])

    for i in range(count):
        question_id = f"{skill_name.lower()[:2]}-{level_prefix}-{len(questions)+1}-sum"
        question_text = random.choice(question_templates)

        # Shuffle options and select a random subset
        shuffled_options = random.sample(options, random.randint(4, min(6, len(options))))

        # For assessment questions, calculate a correct sum (optional)
        correct_sum = None
        if level == "easy":
            # For easy questions, correct sum could be based on first few options
            correct_sum = sum(opt["value"] for opt in shuffled_options[:3])
        elif level == "medium":
            # For medium questions, correct sum could be based on middle options
            start = len(shuffled_options) // 3
            end = 2 * len(shuffled_options) // 3
            correct_sum = sum(opt["value"] for opt in shuffled_options[start:end])
        elif level == "advanced":
            # For advanced questions, correct sum could be based on all options
            correct_sum = sum(opt["value"] for opt in shuffled_options)

        question = generate_sum_options_question(
            question_id=question_id,
            question_text=question_text,
            options=shuffled_options,
            correct_sum=correct_sum if level != "advanced" else None  # No correct sum for advanced (open-ended)
        )

        questions.append(question)

    return questions

def add_sum_options_to_skill_dataset(skill_file_path: str) -> None:
    """
    Add sum options questions to an existing skill dataset.

    Args:
        skill_file_path: Path to the skill JSON file
    """
    try:
        # Read the existing skill dataset
        with open(skill_file_path, 'r') as f:
            skill_data = json.load(f)

        skill_name = skill_data.get("skill", "Unknown Skill")

        # Generate sum options questions for each level
        for level in ["easy", "medium", "advanced"]:
            # Generate 2-3 sum options questions per level
            sum_questions_count = random.randint(2, 3)
            sum_questions = generate_skill_sum_options_questions(skill_name, level, sum_questions_count)

            # Add sum options questions to the existing questions
            if "questions" in skill_data and level in skill_data["questions"]:
                skill_data["questions"][level].extend(sum_questions)
            else:
                if "questions" not in skill_data:
                    skill_data["questions"] = {}
                skill_data["questions"][level] = sum_questions

        # Write the updated skill dataset back to file
        with open(skill_file_path, 'w') as f:
            json.dump(skill_data, f, indent=2)

        print(f"Successfully added sum options questions to {skill_file_path}")

    except Exception as e:
        print(f"Error processing {skill_file_path}: {str(e)}")

def process_all_skills(skills_directory: str) -> None:
    """
    Process all skill datasets in a directory to add sum options questions.

    Args:
        skills_directory: Path to the skills directory
    """
    if not os.path.exists(skills_directory):
        print(f"Directory {skills_directory} does not exist")
        return

    # Get all JSON files in the skills directory
    skill_files = [f for f in os.listdir(skills_directory) if f.endswith('.json')]

    print(f"Processing {len(skill_files)} skill datasets...")

    for skill_file in skill_files:
        skill_file_path = os.path.join(skills_directory, skill_file)
        add_sum_options_to_skill_dataset(skill_file_path)

    print("Finished processing all skill datasets")

if __name__ == "__main__":
    # Example usage
    skills_dir = "./data/skills"

    # Process all skills in the directory
    process_all_skills(skills_dir)

    # Example of generating a single sum options question
    example_options = [
        {"text": "Frontend development", "value": 10},
        {"text": "Backend development", "value": 15},
        {"text": "Database design", "value": 8},
        {"text": "API development", "value": 12},
        {"text": "Testing", "value": 7}
    ]

    example_question = generate_sum_options_question(
        question_id="example-1",
        question_text="Which web development skills do you possess?",
        options=example_options,
        correct_sum=35  # Sum of first three options
    )

    print("\nExample sum options question:")
    print(json.dumps(example_question, indent=2))