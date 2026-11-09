#!/usr/bin/env python3
"""
Script to clean and standardize all skill datasets
"""
import json
import os
import re
from pathlib import Path

# Define the template structure
TEMPLATE = {
    "skill": "",
    "description": "",
    "job_roles": [],
    "questions": {
        "easy": [],
        "medium": [],
        "advanced": []
    }
}

# Define proper question structures
MCQ_TEMPLATE = {
    "id": "",
    "question": "",
    "type": "mcq",
    "options": [],
    "correct_answer": ""
}

SUM_OPTIONS_TEMPLATE = {
    "id": "",
    "question": "",
    "type": "sum-options",
    "options": [],
    "correct_sum": 0
}

OPEN_ENDED_TEMPLATE = {
    "id": "",
    "question": "",
    "type": "open-ended"
}

def clean_question_text(text):
    """Clean and standardize question text"""
    if not text:
        return ""
    # Remove extra whitespace
    text = re.sub(r'\s+', ' ', text.strip())
    # Fix common issues
    text = text.replace('in JavaScript and provide a detailed example. Start Voice Answer Previous Next there not shwin the mcq option in easy leve', '')
    return text

def is_placeholder_option(option):
    """Check if an option is a placeholder"""
    if isinstance(option, str):
        return 'Option A for' in option or 'Option B for' in option or 'Option C for' in option or 'Option D for' in option
    return False

def generate_meaningful_options(skill, question_text):
    """Generate meaningful options based on skill and question"""
    # This is a simplified version - in a real implementation, you might use an LLM
    base_options = [
        f"Fundamental understanding of {skill} concepts",
        f"Intermediate knowledge of {skill} applications",
        f"Advanced proficiency in {skill} techniques",
        f"Expert-level mastery of {skill} principles",
        f"Specialized knowledge in {skill} best practices",
        f"Beginner familiarity with {skill} basics"
    ]

    # Customize based on question keywords
    if 'advantages' in question_text.lower() or 'benefits' in question_text.lower():
        return [
            f"Enhanced productivity and efficiency in {skill}",
            f"Improved scalability and maintainability",
            f"Better collaboration and team workflow",
            f"Reduced development time and costs",
            f"Higher quality and more reliable outcomes",
            f"Only suitable for basic implementation needs"
        ]
    elif 'disadvantages' in question_text.lower() or 'risks' in question_text.lower():
        return [
            f"Potential security vulnerabilities in {skill}",
            f"Performance overhead and resource consumption",
            f"Complexity in implementation and maintenance",
            f"Compatibility issues across platforms",
            f"Learning curve and skill requirements",
            f"Only minor concerns with no significant impact"
        ]
    elif 'integration' in question_text.lower() or 'connect' in question_text.lower():
        return [
            f"Seamless API connectivity with external services",
            f"Database integration for persistent storage",
            f"Frontend framework compatibility",
            f"Cloud platform deployment options",
            f"Third-party library and tool integration",
            f"Basic standalone functionality only"
        ]

    return base_options[:4]  # Return 4 options

def clean_dataset(file_path):
    """Clean a single dataset file"""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)

        # Ensure basic structure
        cleaned_data = TEMPLATE.copy()
        cleaned_data["skill"] = data.get("skill", file_path.stem)
        cleaned_data["description"] = data.get("description", f"Comprehensive knowledge and application of {cleaned_data['skill']} in technical contexts")
        cleaned_data["job_roles"] = data.get("job_roles", data.get("jobRoles", []))

        # Clean questions for each level
        for level in ["easy", "medium", "advanced"]:
            if level in data.get("questions", {}):
                cleaned_questions = []
                for i, question in enumerate(data["questions"][level]):
                    # Skip if question is empty
                    if not question.get("question"):
                        continue

                    # Clean question text
                    question["question"] = clean_question_text(question["question"])

                    # Handle different question types
                    if question.get("type") == "sum-options":
                        # Clean sum-options questions
                        if "options" in question and all(isinstance(opt, dict) and "text" in opt for opt in question["options"]):
                            # Already in correct format
                            cleaned_questions.append(question)
                        elif "options" in question and all(isinstance(opt, str) for opt in question["options"]):
                            # Convert to proper format
                            if not any(is_placeholder_option(opt) for opt in question["options"]):
                                # Options look real, convert to sum-options format
                                new_options = []
                                for j, opt_text in enumerate(question["options"]):
                                    new_options.append({
                                        "text": opt_text,
                                        "value": max(1, 5 - j)  # Decreasing values
                                    })
                                question["options"] = new_options
                                question["correct_sum"] = sum(opt["value"] for opt in question["options"][:3])  # Sum of top 3
                                cleaned_questions.append(question)
                    elif question.get("type") == "open-ended":
                        # Keep open-ended questions as is
                        cleaned_questions.append(question)
                    else:
                        # Handle MCQ questions
                        if "options" in question:
                            if all(is_placeholder_option(opt) for opt in question["options"]):
                                # Replace placeholder options with meaningful ones
                                meaningful_options = generate_meaningful_options(cleaned_data["skill"], question["question"])
                                question["options"] = meaningful_options
                                question["correct_answer"] = meaningful_options[0]  # First option as correct
                                question["type"] = "mcq"
                                cleaned_questions.append(question)
                            elif all(isinstance(opt, str) for opt in question["options"]):
                                # Keep real options
                                if "correct_answer" not in question and "correct_answer" in question:
                                    question["correct_answer"] = question["correct_answer"]
                                elif "answer" in question:
                                    question["correct_answer"] = question["answer"]
                                else:
                                    question["correct_answer"] = question["options"][0]  # Default to first option
                                question["type"] = "mcq"
                                cleaned_questions.append(question)

                cleaned_data["questions"][level] = cleaned_questions

        # Save cleaned data
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(cleaned_data, f, indent=2, ensure_ascii=False)

        return True
    except Exception as e:
        print(f"Error cleaning {file_path}: {e}")
        return False

def main():
    """Main function to clean all datasets"""
    skills_dir = Path("data/skills")
    converted_skills_dir = Path("data/converted_skills")

    # Process both directories
    for directory in [skills_dir, converted_skills_dir]:
        if directory.exists():
            print(f"Cleaning datasets in {directory}")
            for file_path in directory.glob("*.json"):
                if clean_dataset(file_path):
                    print(f"✓ Cleaned {file_path.name}")
                else:
                    print(f"✗ Failed to clean {file_path.name}")

    print("Dataset cleaning complete!")

if __name__ == "__main__":
    main()