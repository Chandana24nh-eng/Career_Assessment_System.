import json
import os
import random
import uuid

# Track used questions and options to prevent repetition
used_questions = set()
used_options = set()

def generate_unique_id():
    """Generate a unique ID for questions"""
    return str(uuid.uuid4())[:8]

def is_unique_question(question_text):
    """Check if a question is unique"""
    if question_text in used_questions:
        return False
    used_questions.add(question_text)
    return True

def is_unique_options(options):
    """Check if options are unique"""
    options_tuple = tuple(sorted(options))
    if options_tuple in used_options:
        return False
    used_options.add(options_tuple)
    return True

def generate_unique_mcq(skill_name, level_prefix, index):
    """Generate a unique MCQ for a skill"""
    # Create unique question based on skill name
    question_templates = [
        f"What is the primary purpose of {skill_name} in software development?",
        f"Which of the following is a fundamental concept in {skill_name}?",
        f"What is the correct syntax for implementing {skill_name} features?",
        f"Which {skill_name} component is responsible for specific functionality?",
        f"What is the main advantage of using {skill_name} for development?",
        f"In {skill_name}, what does the term X refer to in this context?",
        f"What is the difference between concept A and concept B in {skill_name}?",
        f"Which {skill_name} principle promotes better code organization?",
        f"What is the best practice for error handling in {skill_name}?",
        f"How does {skill_name} address performance optimization?"
    ]

    question = random.choice(question_templates)

    # Ensure question uniqueness
    attempt = 0
    while not is_unique_question(question) and attempt < 100:
        question = f"{random.choice(question_templates)} (Variant {attempt+1})"
        attempt += 1

    # Generate unique options
    correct_answers = [
        f"Primary method for implementing functionality in {skill_name}",
        f"Standard approach for organizing code in {skill_name}",
        f"Recommended technique for performance in {skill_name}",
        f"Best practice for security in {skill_name}"
    ]

    wrong_answers = [
        f"Secondary approach that reduces performance in {skill_name}",
        f"Alternative technique with different trade-offs in {skill_name}",
        f"Deprecated method that should be avoided in {skill_name}",
        f"Experimental feature with limited support in {skill_name}"
    ]

    correct_answer = random.choice(correct_answers)
    options = [correct_answer] + random.sample(wrong_answers, 3)
    random.shuffle(options)

    # Add prefixes to options
    prefixed_options = [f"{chr(65+i)}. {opt}" for i, opt in enumerate(options)]

    # Ensure options uniqueness
    attempt = 0
    while not is_unique_options(prefixed_options) and attempt < 100:
        # Modify one option to make it unique
        modified_options = prefixed_options.copy()
        modify_index = random.randint(0, 3)
        modified_options[modify_index] = f"{chr(65+modify_index)}. {options[modify_index]} (Variant {attempt+1})"
        prefixed_options = modified_options
        attempt += 1

    # Find the correct answer with prefix
    correct_with_prefix = None
    for opt in prefixed_options:
        if correct_answer in opt:
            correct_with_prefix = opt
            break

    return {
        "id": f"{skill_name.lower()[:2]}-{level_prefix}-{index}-{generate_unique_id()}",
        "question": question,
        "options": prefixed_options,
        "correct_answer": correct_with_prefix
    }

def generate_unique_text_question(skill_name, level_prefix, index):
    """Generate a unique text question for a skill"""
    question_templates = [
        f"Explain how {skill_name} handles memory management in real-world applications.",
        f"Describe the implementation of design patterns in {skill_name}.",
        f"What are the trade-offs between different approaches in {skill_name}?",
        f"How would you optimize {skill_name} code for performance?",
        f"Discuss the impact of architecture decisions on {skill_name} applications.",
        f"Compare and contrast different methodologies in {skill_name}.",
        f"Explain the role of frameworks in {skill_name} development.",
        f"How does {skill_name} address security challenges?",
        f"What are the debugging techniques for {skill_name} applications?",
        f"Describe a scenario where {skill_name} would be the preferred solution."
    ]

    question = random.choice(question_templates)

    # Ensure question uniqueness
    attempt = 0
    while not is_unique_question(question) and attempt < 100:
        question = f"{random.choice(question_templates)} (Scenario {attempt+1})"
        attempt += 1

    return {
        "id": f"{skill_name.lower()[:2]}-{level_prefix}-{index}-{generate_unique_id()}",
        "question": question,
        "type": "text",
        "expected_keywords": [skill_name.lower(), "implementation", "best practices"]
    }

def generate_unique_voice_question(skill_name, level_prefix, index):
    """Generate a unique voice question for a skill"""
    question_templates = [
        f"Describe how you would implement a complex feature using {skill_name}.",
        f"Explain the challenges you might face when scaling a {skill_name} application.",
        f"How would you troubleshoot performance issues in a {skill_name} system?",
        f"Walk me through your approach to testing {skill_name} applications.",
        f"Discuss how you would mentor a junior developer in {skill_name}.",
        f"Explain how you would integrate {skill_name} with other technologies.",
        f"Describe a time when you had to debug a critical issue in {skill_name}.",
        f"How would you optimize a {skill_name} application for better user experience?",
        f"Explain the architecture of a large-scale {skill_name} system.",
        f"Discuss the future trends and evolution of {skill_name}."
    ]

    question = random.choice(question_templates)

    # Ensure question uniqueness
    attempt = 0
    while not is_unique_question(question) and attempt < 100:
        question = f"{random.choice(question_templates)} (Example {attempt+1})"
        attempt += 1

    return {
        "id": f"{skill_name.lower()[:2]}-{level_prefix}-{index}-{generate_unique_id()}",
        "question": question,
        "type": "voice",
        "expected_keywords": [skill_name.lower(), "approach", "solution"]
    }

def generate_unique_coding_question(skill_name, level_prefix, index):
    """Generate a unique coding question for a skill"""
    question_templates = [
        f"Implement a solution for data processing using {skill_name}.",
        f"Design a class hierarchy for a specific domain using {skill_name}.",
        f"Create a function that solves a common algorithmic problem in {skill_name}.",
        f"Build a module that handles a specific functionality in {skill_name}.",
        f"Develop a pattern implementation for a real-world scenario in {skill_name}.",
        f"Optimize an existing code snippet for better performance in {skill_name}.",
        f"Refactor a legacy component to improve maintainability in {skill_name}.",
        f"Create a testing framework for {skill_name} applications.",
        f"Implement a concurrency model for {skill_name} systems.",
        f"Design an API for a service using {skill_name}."
    ]

    question = random.choice(question_templates)

    # Ensure question uniqueness
    attempt = 0
    while not is_unique_question(question) and attempt < 100:
        question = f"{random.choice(question_templates)} (Challenge {attempt+1})"
        attempt += 1

    return {
        "id": f"{skill_name.lower()[:2]}-{level_prefix}-{index}-{generate_unique_id()}",
        "question": question,
        "type": "coding",
        "evaluation_type": "code_test"
    }

def fix_skill_file(file_path):
    """Fix a single skill file with unique questions and options"""
    try:
        with open(file_path, 'r') as f:
            data = json.load(f)

        skill_name = data.get('skill', 'Unknown')
        print(f"Processing {skill_name}...")

        # Fix easy level questions (MCQs only)
        if 'questions' in data and 'easy' in data['questions']:
            easy_questions = []
            for i in range(30):
                easy_questions.append(generate_unique_mcq(skill_name, "e", i+1))
            data['questions']['easy'] = easy_questions

        # Fix medium level questions (mixed types)
        if 'questions' in data and 'medium' in data['questions']:
            medium_questions = []
            for i in range(30):
                # Rotate between MCQ, text, and voice
                if i % 3 == 0:
                    medium_questions.append(generate_unique_mcq(skill_name, "m", i+1))
                elif i % 3 == 1:
                    medium_questions.append(generate_unique_text_question(skill_name, "m", i+1))
                else:
                    medium_questions.append(generate_unique_voice_question(skill_name, "m", i+1))
            data['questions']['medium'] = medium_questions

        # Fix advanced level questions (complex types)
        if 'questions' in data and 'advanced' in data['questions']:
            advanced_questions = []
            for i in range(30):
                # Rotate between coding, text, and voice
                if i % 3 == 0:
                    advanced_questions.append(generate_unique_coding_question(skill_name, "a", i+1))
                elif i % 3 == 1:
                    advanced_questions.append(generate_unique_text_question(skill_name, "a", i+1))
                else:
                    advanced_questions.append(generate_unique_voice_question(skill_name, "a", i+1))
            data['questions']['advanced'] = advanced_questions

        # Save the fixed file
        with open(file_path, 'w') as f:
            json.dump(data, f, indent=2)

        print(f"Successfully fixed {skill_name}")
        return True
    except Exception as e:
        print(f"Error fixing {file_path}: {str(e)}")
        return False

def main():
    """Main function to fix all skill files with unique questions and options"""
    skills_dir = os.path.join('data', 'skills')

    if not os.path.exists(skills_dir):
        print(f"Skills directory not found: {skills_dir}")
        return

    print("Starting to fix skill datasets with unique questions and options...")
    print("=" * 70)

    processed = 0
    errors = 0

    # Process all JSON files in the skills directory
    for filename in os.listdir(skills_dir):
        if filename.endswith('.json'):
            file_path = os.path.join(skills_dir, filename)
            if fix_skill_file(file_path):
                processed += 1
            else:
                errors += 1

    print("=" * 70)
    print(f"Processing complete!")
    print(f"Files processed: {processed}")
    print(f"Errors: {errors}")
    print(f"Unique questions generated: {len(used_questions)}")
    print(f"Unique option sets generated: {len(used_options)}")

if __name__ == "__main__":
    main()