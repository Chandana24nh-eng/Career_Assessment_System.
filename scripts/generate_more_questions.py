#!/usr/bin/env python3
"""
Script to generate more questions for skills datasets.
Each skill will have 600+ MCQ questions and 600+ open-ended questions per level.
"""

import json
import os
import random
from typing import List, Dict, Any

# Sample question templates for MCQs
MCQ_TEMPLATES = [
    "What is the primary purpose of {} in {}?",
    "Which of the following best describes {} in {}?",
    "What are the advantages of using {} in {}?",
    "What are the disadvantages of using {} in {}?",
    "When would you choose {} over alternative approaches in {}?",
    "How does {} differ from similar concepts in {}?",
    "What are the key features of {} in {}?",
    "Why is {} important in modern {} practices?",
    "Describe a situation where {} would be beneficial in {}.",
    "What are common mistakes when using {} in {}?",
    "How would you troubleshoot common issues with {} in {}?",
    "What are the potential risks of misusing {} in {} and how can they be mitigated?",
    "How would you optimize the use of {} in a large-scale {} environment?",
    "Explain how {} integrates with other technologies or methodologies in {}.",
    "Compare and contrast {} with alternative approaches in {}. When would you choose each?",
    "What are the future trends in {} and how might they impact current {} practices?",
    "Explain the advanced features of {} in {} and provide use cases.",
    "Describe best practices for implementing {} in an enterprise {} setting.",
    "How would you measure the effectiveness of {} in achieving {} business objectives?",
    "Describe a complex scenario where {} would be applied in {}. What challenges might arise?"
]

# Sample question templates for open-ended questions
OPEN_ENDED_TEMPLATES = [
    "Explain the concept of {} in {} and provide a detailed example.",
    "Describe your experience with {} in {} and how you've applied it in real-world scenarios.",
    "How would you approach implementing {} in a large-scale {} project?",
    "What challenges have you faced when working with {} in {} and how did you overcome them?",
    "Discuss the evolution of {} in {} and where you see it heading in the future.",
    "Compare and contrast different approaches to {} in {}. Which do you prefer and why?",
    "Explain how {} in {} can be optimized for better performance.",
    "Describe a time when you had to troubleshoot a complex issue with {} in {}. What was your approach?",
    "How do you ensure best practices when working with {} in {}?",
    "What are the key considerations when designing a solution that involves {} in {}?",
    "Discuss the role of {} in {} within a modern development team.",
    "How would you mentor a junior developer who is learning {} in {}?",
    "Explain how {} in {} integrates with other components of a system.",
    "What are the security implications of using {} in {} and how can they be addressed?",
    "Describe a situation where {} in {} was critical to the success of a project.",
    "How do you stay updated with the latest developments in {} in {}?",
    "What are the trade-offs between different implementation approaches for {} in {}?",
    "Explain how you would test and validate a solution that uses {} in {}.",
    "Describe how {} in {} can be scaled to handle increased load.",
    "What are the common pitfalls to avoid when working with {} in {}?"
]

# Sample options for MCQs
OPTIONS = [
    "Option A for {} question #{}",
    "Option B for {} question #{}",
    "Option C for {} question #{}",
    "Option D for {} question #{}"
]

def generate_mcq_question(skill_name: str, level: str, question_id: str, question_number: int) -> Dict[str, Any]:
    """
    Generate an MCQ question for a specific skill and level.

    Args:
        skill_name: Name of the skill
        level: Difficulty level (easy, medium, advanced)
        question_id: Unique identifier for the question
        question_number: Question number for template variation

    Returns:
        Dictionary representing the MCQ question
    """
    # Select a random template and fill it with the skill name
    template = random.choice(MCQ_TEMPLATES)
    question_text = template.format(skill_name, skill_name)

    # Generate options
    options = [option.format(skill_name, question_number) for option in OPTIONS]

    # Generate a random correct answer (0-3 for A-D)
    correct_answer = random.randint(0, 3)

    return {
        "id": question_id,
        "question": question_text,
        "options": options,
        "correct_answer": correct_answer
    }

def generate_open_ended_question(skill_name: str, level: str, question_id: str, question_number: int) -> Dict[str, Any]:
    """
    Generate an open-ended question for a specific skill and level.

    Args:
        skill_name: Name of the skill
        level: Difficulty level (easy, medium, advanced)
        question_id: Unique identifier for the question
        question_number: Question number for template variation

    Returns:
        Dictionary representing the open-ended question
    """
    # Select a random template and fill it with the skill name
    template = random.choice(OPEN_ENDED_TEMPLATES)
    question_text = template.format(skill_name, skill_name)

    return {
        "id": question_id,
        "question": question_text,
        "type": "open-ended"
    }

def generate_questions_for_skill(skill_file_path: str, target_count: int = 600) -> None:
    """
    Generate questions for a specific skill to reach the target count.

    Args:
        skill_file_path: Path to the skill JSON file
        target_count: Target number of questions per level and type
    """
    try:
        # Read the existing skill dataset
        with open(skill_file_path, 'r') as f:
            skill_data = json.load(f)

        skill_name = skill_data.get("skill", "Unknown Skill")
        print(f"Processing {skill_name}...")

        # Generate questions for each level
        for level in ["easy", "medium", "advanced"]:
            level_prefix = level[0]  # e, m, a

            # Initialize questions arrays if they don't exist
            if "questions" not in skill_data:
                skill_data["questions"] = {}

            if level not in skill_data["questions"]:
                skill_data["questions"][level] = []

            # Separate MCQ and open-ended questions
            mcq_questions = [q for q in skill_data["questions"][level] if q.get("type") != "open-ended" and "options" in q]
            open_ended_questions = [q for q in skill_data["questions"][level] if q.get("type") == "open-ended" or "options" not in q]

            # Count existing sum-options questions (we'll keep them as is)
            sum_options_questions = [q for q in skill_data["questions"][level] if q.get("type") == "sum-options"]

            # Generate more MCQ questions if needed
            current_mcq_count = len(mcq_questions)
            mcq_to_generate = max(0, target_count - current_mcq_count)

            for i in range(mcq_to_generate):
                question_id = f"{skill_name.lower()[:2]}-{level_prefix}-{len(mcq_questions)+i+1}"
                question = generate_mcq_question(skill_name, level, question_id, len(mcq_questions)+i+1)
                mcq_questions.append(question)

            # Generate more open-ended questions if needed
            current_open_ended_count = len(open_ended_questions)
            open_ended_to_generate = max(0, target_count - current_open_ended_count)

            for i in range(open_ended_to_generate):
                question_id = f"{skill_name.lower()[:2]}-{level_prefix}-open-{len(open_ended_questions)+i+1}"
                question = generate_open_ended_question(skill_name, level, question_id, len(open_ended_questions)+i+1)
                open_ended_questions.append(question)

            # Combine all questions for this level
            # Shuffle to mix the question types
            all_questions = mcq_questions + open_ended_questions + sum_options_questions
            random.shuffle(all_questions)

            # Update the skill data
            skill_data["questions"][level] = all_questions

            print(f"  {level.capitalize()} level: {len(mcq_questions)} MCQs, {len(open_ended_questions)} open-ended, {len(sum_options_questions)} sum-options")

        # Write the updated skill dataset back to file
        with open(skill_file_path, 'w') as f:
            json.dump(skill_data, f, indent=2)

        print(f"Successfully updated {skill_file_path}")

    except Exception as e:
        print(f"Error processing {skill_file_path}: {str(e)}")

def process_all_skills(skills_directory: str, target_count: int = 600) -> None:
    """
    Process all skill datasets in a directory to generate more questions.

    Args:
        skills_directory: Path to the skills directory
        target_count: Target number of questions per level and type
    """
    if not os.path.exists(skills_directory):
        print(f"Directory {skills_directory} does not exist")
        return

    # Get all JSON files in the skills directory
    skill_files = [f for f in os.listdir(skills_directory) if f.endswith('.json')]

    print(f"Processing {len(skill_files)} skill datasets...")

    # Process first few skills as examples
    for i, skill_file in enumerate(skill_files):
        skill_file_path = os.path.join(skills_directory, skill_file)
        generate_questions_for_skill(skill_file_path, target_count)

        # Process all skills
        # For testing, we can limit the number of skills processed
        # if i >= 2:  # Process only first 3 skills for testing
        #     break

    print("Finished processing skill datasets")

if __name__ == "__main__":
    # Process all skills in the directory
    skills_dir = "./data/skills"
    process_all_skills(skills_dir, target_count=600)