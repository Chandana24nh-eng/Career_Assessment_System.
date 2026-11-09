"""
Generate Skill-Based Question Datasets
Following the correct model: Skill → difficulty → question type
"""
import json
import os
import random

# Define technical skills
technical_skills = [
    "python", "javascript", "java", "c++", "csharp", "go", "rust", "typescript",
    "html", "css", "react", "angular", "vue", "nodejs", "express", "django",
    "flask", "spring", "hibernate", "mysql", "postgresql", "mongodb", "redis",
    "docker", "kubernetes", "aws", "azure", "gcp", "git", "linux", "bash",
    "data_structures", "algorithms", "system_design", "api_design", "microservices",
    "machine_learning", "deep_learning", "nlp", "computer_vision", "statistics",
    "data_analysis", "data_visualization", "pandas", "numpy", "scikit_learn",
    "tensorflow", "pytorch", "hadoop", "spark", "hive", "kafka", "elasticsearch"
]

# Define non-technical skills
non_technical_skills = [
    "leadership", "communication", "teamwork", "problem_solving", "critical_thinking",
    "time_management", "adaptability", "emotional_intelligence", "negotiation",
    "conflict_resolution", "public_speaking", "writing", "research", "analysis",
    "creativity", "innovation", "strategic_thinking", "decision_making", "ethics",
    "integrity", "collaboration", "customer_service", "sales", "marketing"
]

def generate_mcq_questions(skill, difficulty, count, question_base_text):
    """Generate MCQ questions for a skill at a specific difficulty level"""
    questions = []
    for i in range(count):
        question = {
            "id": f"MCQ_{skill.upper()}_{difficulty.upper()}_{i+1:03d}",
            "type": "mcq",
            "difficulty": difficulty,
            "question": f"{question_base_text} (Skill: {skill}, Difficulty: {difficulty})",
            "options": [
                f"Option A for {skill}",
                f"Option B for {skill}",
                f"Option C for {skill}",
                f"Option D for {skill}"
            ],
            "answer": f"Option B for {skill}",
            "keywords": [skill, difficulty],
            "ideal_answer": f"The ideal answer for {skill} at {difficulty} level involves understanding core concepts."
        }
        questions.append(question)
    return questions

def generate_coding_questions(skill, difficulty, count, question_base_text):
    """Generate coding questions for a skill at a specific difficulty level"""
    questions = []
    for i in range(count):
        question = {
            "id": f"CODING_{skill.upper()}_{difficulty.upper()}_{i+1:03d}",
            "type": "coding",
            "difficulty": difficulty,
            "question": f"{question_base_text} (Skill: {skill}, Difficulty: {difficulty})",
            "options": [],
            "answer": "",
            "keywords": [skill, difficulty],
            "ideal_answer": f"Expected solution for {skill} at {difficulty} level",
            "template": f"// Template code for {skill} challenge\nfunction solution() {{\n  // Your code here\n}}"
        }
        questions.append(question)
    return questions

def generate_hr_scenario_questions(skill, count, question_base_text):
    """Generate HR/Scenario questions for a skill"""
    questions = []
    for i in range(count):
        question = {
            "id": f"HR_{skill.upper()}_{i+1:03d}",
            "type": "hr_scenario",
            "difficulty": "medium",  # HR questions are typically medium difficulty
            "question": f"{question_base_text} (Skill: {skill})",
            "options": [],
            "answer": "",
            "keywords": [skill, "behavioral"],
            "ideal_answer": f"An ideal response would demonstrate {skill} skills with specific examples and outcomes."
        }
        questions.append(question)
    return questions

def create_skill_based_questions():
    """Create question datasets organized by skill"""
    # Create directories if they don't exist
    os.makedirs("datasets/technical/questions", exist_ok=True)
    os.makedirs("datasets/non_technical/questions", exist_ok=True)

    print("Generating technical skill-based questions...")

    # Generate questions for each technical skill
    for skill in technical_skills:
        all_skill_questions = []

        # Generate MCQs for each difficulty level
        easy_mcqs = generate_mcq_questions(
            skill, "easy", 15,
            f"Basic question about {skill} concepts"
        )
        all_skill_questions.extend(easy_mcqs)

        medium_mcqs = generate_mcq_questions(
            skill, "medium", 15,
            f"Intermediate question about {skill} implementation"
        )
        all_skill_questions.extend(medium_mcqs)

        hard_mcqs = generate_mcq_questions(
            skill, "hard", 10,
            f"Advanced question about {skill} optimization"
        )
        all_skill_questions.extend(hard_mcqs)

        # Generate coding questions for each difficulty level
        easy_coding = generate_coding_questions(
            skill, "easy", 2,
            f"Write a simple function using {skill}"
        )
        all_skill_questions.extend(easy_coding)

        medium_coding = generate_coding_questions(
            skill, "medium", 3,
            f"Implement a {skill} solution for a common problem"
        )
        all_skill_questions.extend(medium_coding)

        hard_coding = generate_coding_questions(
            skill, "hard", 2,
            f"Design an optimized {skill} system"
        )
        all_skill_questions.extend(hard_coding)

        # Save questions for this skill
        with open(f"datasets/technical/questions/{skill}.json", "w") as f:
            json.dump(all_skill_questions, f, indent=2)

        print(f"  Generated {len(all_skill_questions)} questions for {skill}")

    print("\nGenerating non-technical skill-based questions...")

    # Generate questions for each non-technical skill
    for skill in non_technical_skills:
        all_skill_questions = []

        # Generate MCQs for each difficulty level
        easy_mcqs = generate_mcq_questions(
            skill, "easy", 10,
            f"Basic question about {skill} concepts"
        )
        all_skill_questions.extend(easy_mcqs)

        medium_mcqs = generate_mcq_questions(
            skill, "medium", 10,
            f"Intermediate question about {skill} application"
        )
        all_skill_questions.extend(medium_mcqs)

        hard_mcqs = generate_mcq_questions(
            skill, "hard", 5,
            f"Advanced question about {skill} in complex scenarios"
        )
        all_skill_questions.extend(hard_mcqs)

        # Generate HR/Scenario questions
        hr_questions = generate_hr_scenario_questions(
            skill, 10,
            f"Describe a situation where you demonstrated strong {skill}"
        )
        all_skill_questions.extend(hr_questions)

        # Save questions for this skill
        with open(f"datasets/non_technical/questions/{skill}.json", "w") as f:
            json.dump(all_skill_questions, f, indent=2)

        print(f"  Generated {len(all_skill_questions)} questions for {skill}")

    # Calculate totals
    total_tech_mcqs = 15*len(technical_skills) + 15*len(technical_skills) + 10*len(technical_skills)  # Easy + Medium + Hard
    total_tech_coding = 2*len(technical_skills) + 3*len(technical_skills) + 2*len(technical_skills)  # Easy + Medium + Hard
    total_nontech_mcqs = 10*len(non_technical_skills) + 10*len(non_technical_skills) + 5*len(non_technical_skills)  # Easy + Medium + Hard
    total_hr_questions = 10*len(non_technical_skills)

    print(f"\n--- SUMMARY ---")
    print(f"Technical MCQs: {total_tech_mcqs}")
    print(f"Technical Coding: {total_tech_coding}")
    print(f"Non-Technical MCQs: {total_nontech_mcqs}")
    print(f"HR/Scenario Questions: {total_hr_questions}")
    print(f"TOTAL QUESTIONS: {total_tech_mcqs + total_tech_coding + total_nontech_mcqs + total_hr_questions}")

def create_job_role_mappings():
    """Create job role mappings that select skills from the skill-based question pools"""
    job_roles = []

    # Create sample job roles that select from the skill pools
    for i in range(1, 51):  # 50 job roles
        role = {
            "job_role_id": f"JR{i:03d}",
            "job_role_name": f"Job Role {i}",
            "category": random.choice(["technical", "non-technical"]),
            "required_skills": [],
            "skill_weight": {}
        }

        # Select 5 technical skills and 3 non-technical skills (as per requirements)
        if role["category"] == "technical":
            selected_tech_skills = random.sample(technical_skills, 5)
            selected_nontech_skills = random.sample(non_technical_skills, 3)
        else:
            selected_tech_skills = random.sample(technical_skills, 3)  # Fewer technical for non-tech roles
            selected_nontech_skills = random.sample(non_technical_skills, 5)

        all_selected_skills = selected_tech_skills + selected_nontech_skills
        role["required_skills"] = all_selected_skills

        # Calculate skill weights (they should sum to 1.0)
        for skill in all_selected_skills:
            weight = round(random.uniform(0.05, 0.25), 2)
            role["skill_weight"][skill] = weight

        # Adjust to make the total equal to 1.0
        total_weight = sum(role["skill_weight"].values())
        if total_weight != 1.0:
            last_skill = all_selected_skills[-1]
            role["skill_weight"][last_skill] = round(1.0 - (total_weight - role["skill_weight"][last_skill]), 2)

        role["experience_level"] = random.choice(["fresher", "junior", "senior"])
        job_roles.append(role)

    # Save job role mappings
    with open("datasets/job_role_skill_mappings.json", "w") as f:
        json.dump(job_roles, f, indent=2)

    print(f"\nGenerated {len(job_roles)} job role mappings")

if __name__ == "__main__":
    create_skill_based_questions()
    create_job_role_mappings()
    print("\nSkill-based question datasets generated successfully!")