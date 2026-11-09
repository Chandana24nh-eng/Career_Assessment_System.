import json
import os
import random

# Define skill categories
technical_skills = [
    "python", "java", "javascript", "react", "angular", "vue", "nodejs", "express",
    "mongodb", "postgresql", "mysql", "django", "flask", "spring", "hibernate",
    "docker", "kubernetes", "aws", "azure", "gcp", "git", "linux", "bash",
    "typescript", "csharp", "php", "ruby", "go", "rust", "scala", "swift",
    "kotlin", "flutter", "android", "ios", "html", "css", "sass", "less",
    "webpack", "babel", "jest", "mocha", "chai", "cypress", "selenium",
    "tensorflow", "pytorch", "numpy", "pandas", "matplotlib", "seaborn",
    "scipy", "sklearn", "opencv", "flask", "fastapi", "graphql", "rest",
    "soap", "oauth", "jwt", "redis", "elasticsearch", "rabbitmq", "kafka"
]

non_technical_skills = [
    "communication", "leadership", "teamwork", "problem_solving", "critical_thinking",
    "creativity", "adaptability", "emotional_intelligence", "negotiation",
    "conflict_resolution", "time_management", "project_management", "strategic_planning",
    "decision_making", "analytical_thinking", "customer_service", "sales",
    "marketing", "finance", "accounting", "human_resources", "recruitment",
    "training", "coaching", "mentoring", "public_speaking", "writing", "research",
    "data_analysis", "presentation", "networking", "cultural_awareness",
    "interpersonal_skills", "stress_management", "prioritization", "organization",
    "active_listening", "persuasion", "influence", "change_management",
    "stakeholder_management", "budgeting", "reporting", "process_improvement",
    "quality_assurance", "compliance", "ethics", "business_development",
    "branding", "content_creation", "social_media", "seo", "crm", "erp"
]

def generate_questions(skill_name, num_questions=300):
    """Generate questions for a given skill"""
    questions = {"easy": [], "medium": [], "advanced": []}

    # Define sample questions templates
    easy_templates = [
        f"What is the basic concept of {skill_name.replace('_', ' ')}?",
        f"Which of the following is a fundamental principle of {skill_name.replace('_', ' ')}?",
        f"What is the primary purpose of {skill_name.replace('_', ' ')}?",
        f"How does {skill_name.replace('_', ' ')} benefit organizations?",
        f"What are the basic components of {skill_name.replace('_', ' ')}?"
    ]

    medium_templates = [
        f"How would you implement {skill_name.replace('_', ' ')} in a real-world scenario?",
        f"What are the key challenges when working with {skill_name.replace('_', ' ')}?",
        f"How does {skill_name.replace('_', ' ')} integrate with other technologies?",
        f"What best practices should be followed for {skill_name.replace('_', ' ')}?",
        f"When should you use {skill_name.replace('_', ' ')} in a project?"
    ]

    advanced_templates = [
        f"Analyze the advanced applications of {skill_name.replace('_', ' ')} in enterprise environments.",
        f"Explain the complex interactions between {skill_name.replace('_', ' ')} and related technologies.",
        f"Evaluate the strategic implications of implementing {skill_name.replace('_', ' ')} in an organization.",
        f"Compare different methodologies for implementing {skill_name.replace('_', ' ')} and their trade-offs.",
        f"Describe how {skill_name.replace('_', ' ')} contributes to organizational success in complex scenarios."
    ]

    # Calculate questions per difficulty level
    easy_count = num_questions // 3
    medium_count = num_questions // 3
    advanced_count = num_questions - easy_count - medium_count

    # Generate easy questions
    for i in range(easy_count):
        question_id = f"{skill_name.upper()[:4]}_EASY_{i+1:03d}"
        question = {
            "id": question_id,
            "type": "mcq" if i % 2 == 0 else "open",
            "difficulty": "easy",
            "question": random.choice(easy_templates) + f" Question #{i+1}",
            "keywords": [skill_name.replace('_', ' '), "basic", "fundamental"],
            "track": "technical" if skill_name in technical_skills else "non_technical",
            "round_type": "mcq"
        }

        if i % 2 == 0:  # Add options for MCQ
            question["options"] = [
                f"Option A for question {i+1}",
                f"Option B for question {i+1}",
                f"Option C for question {i+1}",
                f"Option D for question {i+1}"
            ]
            question["correct_answer"] = f"Option A for question {i+1}"
            question["explanation"] = f"This is the explanation for question {i+1}."

        questions["easy"].append(question)

    # Generate medium questions
    for i in range(medium_count):
        question_id = f"{skill_name.upper()[:4]}_MEDIUM_{i+1:03d}"
        question = {
            "id": question_id,
            "type": "mcq" if i % 2 == 0 else "open",
            "difficulty": "medium",
            "question": random.choice(medium_templates) + f" Question #{i+1}",
            "keywords": [skill_name.replace('_', ' '), "intermediate", "application"],
            "track": "technical" if skill_name in technical_skills else "non_technical",
            "round_type": "mcq"
        }

        if i % 2 == 0:  # Add options for MCQ
            question["options"] = [
                f"Option A for medium question {i+1}",
                f"Option B for medium question {i+1}",
                f"Option C for medium question {i+1}",
                f"Option D for medium question {i+1}"
            ]
            question["correct_answer"] = f"Option B for medium question {i+1}"
            question["explanation"] = f"This is the explanation for medium question {i+1}."

        questions["medium"].append(question)

    # Generate advanced questions
    for i in range(advanced_count):
        question_id = f"{skill_name.upper()[:4]}_ADVANCED_{i+1:03d}"
        question = {
            "id": question_id,
            "type": "open",
            "difficulty": "advanced",
            "question": random.choice(advanced_templates) + f" Question #{i+1}",
            "keywords": [skill_name.replace('_', ' '), "advanced", "strategic", "complex"],
            "track": "technical" if skill_name in technical_skills else "non_technical",
            "round_type": "mcq"
        }

        questions["advanced"].append(question)

    return questions

def create_skill_dataset(skill_name, skill_type, num_questions=300):
    """Create a complete skill dataset"""
    skill_id = f"{skill_name}_extended"
    skill_display_name = skill_name.replace('_', ' ').title()

    dataset = {
        "skill_name": f"{skill_display_name} Extended",
        "skill_id": skill_id,
        "description": f"Comprehensive {skill_display_name} concepts and applications with extensive question coverage",
        "questions": generate_questions(skill_name, num_questions)
    }

    return dataset

def main():
    # Create directories if they don't exist
    tech_dir = "../data/skills/technical"
    nontech_dir = "../data/skills/non_technical"

    os.makedirs(tech_dir, exist_ok=True)
    os.makedirs(nontech_dir, exist_ok=True)

    print("Generating technical skill datasets...")
    for i, skill in enumerate(technical_skills):
        dataset = create_skill_dataset(skill, "technical")
        filename = os.path.join(tech_dir, f"{skill}_extended.json")

        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(dataset, f, indent=2, ensure_ascii=False)

        print(f"Created: {filename} ({len(dataset['questions']['easy']) + len(dataset['questions']['medium']) + len(dataset['questions']['advanced'])} questions)")

    print("\nGenerating non-technical skill datasets...")
    for i, skill in enumerate(non_technical_skills):
        dataset = create_skill_dataset(skill, "non_technical")
        filename = os.path.join(nontech_dir, f"{skill}_extended.json")

        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(dataset, f, indent=2, ensure_ascii=False)

        print(f"Created: {filename} ({len(dataset['questions']['easy']) + len(dataset['questions']['medium']) + len(dataset['questions']['advanced'])} questions)")

    print(f"\nTotal datasets created:")
    print(f"- Technical: {len(technical_skills)}")
    print(f"- Non-technical: {len(non_technical_skills)}")
    print(f"- Total: {len(technical_skills) + len(non_technical_skills)}")
    print(f"- Each with ~300+ questions")

if __name__ == "__main__":
    main()