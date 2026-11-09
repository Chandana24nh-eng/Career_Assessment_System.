import json
import os
import random

# Create directory structure if it doesn't exist
os.makedirs("datasets/technical/questions", exist_ok=True)
os.makedirs("datasets/non_technical/questions", exist_ok=True)
os.makedirs("datasets/metadata", exist_ok=True)

# Define sample skills for different categories
technical_skills = [
    "python", "javascript", "java", "c++", "csharp", "go", "rust", "typescript",
    "html", "css", "react", "angular", "vue", "nodejs", "express", "django",
    "flask", "spring", "hibernate", "mysql", "postgresql", "mongodb", "redis",
    "docker", "kubernetes", "aws", "azure", "gcp", "git", "linux", "bash",
    "data_structures", "algorithms", "system_design", "api_design", "microservices",
    "machine_learning", "deep_learning", "nlp", "computer_vision", "statistics",
    "data_analysis", "data_visualization", "pandas", "numpy", "scikit_learn",
    "tensorflow", "pytorch", "hadoop", "spark", "hive", "kafka", "elasticsearch",
    "jenkins", "ci_cd", "testing", "agile", "scrum", "product_management",
    "cybersecurity", "networking", "devops", "terraform", "ansible", "jenkins",
    "mobile_development", "ios", "android", "flutter", "react_native", "ui_design",
    "ux_design", "figma", "sketch", "adobe_cc", "illustrator", "photoshop"
]

non_technical_skills = [
    "leadership", "communication", "teamwork", "problem_solving", "critical_thinking",
    "time_management", "adaptability", "emotional_intelligence", "negotiation",
    "conflict_resolution", "public_speaking", "writing", "research", "analysis",
    "creativity", "innovation", "strategic_thinking", "decision_making", "ethics",
    "integrity", "collaboration", "customer_service", "sales", "marketing",
    "business_development", "project_management", "risk_management", "budgeting",
    "stakeholder_management", "change_management", "quality_assurance", "compliance",
    "legal_knowledge", "financial_analysis", "accounting", "human_resources",
    "recruitment", "talent_management", "training", "mentoring", "coaching",
    "facilitation", "presentation", "negotiation", "persuasion", "influence",
    "cultural_awareness", "multilingual", "foreign_languages", "international_business",
    "supply_chain", "operations", "logistics", "procurement", "inventory_management",
    "process_improvement", "lean_six_sigma", "quality_control", "safety_management",
    "environmental_compliance", "sustainability", "corporate_social_responsibility"
]

# Define job roles
job_roles = [
    {"id": "JR001", "name": "Software Engineer", "category": "technical", "level": "junior"},
    {"id": "JR002", "name": "Senior Software Engineer", "category": "technical", "level": "senior"},
    {"id": "JR003", "name": "Data Scientist", "category": "technical", "level": "junior"},
    {"id": "JR004", "name": "Product Manager", "category": "non-technical", "level": "senior"},
    {"id": "JR005", "name": "UX Designer", "category": "technical", "level": "junior"},
    {"id": "JR006", "name": "Project Manager", "category": "non-technical", "level": "senior"},
    {"id": "JR007", "name": "Marketing Specialist", "category": "non-technical", "level": "fresher"},
    {"id": "JR008", "name": "DevOps Engineer", "category": "technical", "level": "junior"},
    {"id": "JR009", "name": "Business Analyst", "category": "non-technical", "level": "junior"},
    {"id": "JR100", "name": "HR Manager", "category": "non-technical", "level": "senior"}
]

# Generate job roles dataset
job_roles_data = []
for i, role in enumerate(job_roles):
    # Select 5-8 random skills for each role
    if role["category"] == "technical":
        skills = random.sample(technical_skills, min(8, len(technical_skills)))
    else:
        skills = random.sample(non_technical_skills, min(8, len(non_technical_skills)))

    # Calculate skill weights (they should sum to 1.0)
    skill_weights = {}
    total_weight = 0
    for skill in skills[:7]:  # Use first 7 skills
        weight = round(random.uniform(0.05, 0.25), 2)
        skill_weights[skill] = weight
        total_weight += weight

    # Adjust the last skill to make the total equal to 1.0
    if len(skills) > 0:
        last_skill = skills[7] if len(skills) > 7 else skills[-1]
        skill_weights[last_skill] = round(1.0 - total_weight, 2)

    job_role = {
        "job_role_id": f"JR{i+1:03d}",
        "job_role_name": role["name"],
        "category": role["category"],
        "required_skills": skills[:8],  # Limit to 8 skills
        "skill_weight": skill_weights,
        "experience_level": role["level"]
    }
    job_roles_data.append(job_role)

# Write job roles dataset
with open("datasets/job_roles.json", "w") as f:
    json.dump(job_roles_data, f, indent=2)

# Generate skills dataset
skills_data = []

# Add technical skills
for i, skill in enumerate(technical_skills):
    skill_entry = {
        "skill_id": f"SK{i+1:03d}",
        "skill_name": skill,
        "skill_type": "technical",
        "related_roles": [role["name"] for role in random.sample(job_roles, min(3, len(job_roles)))] if random.choice([True, False]) else [role["name"] for role in job_roles if role["category"] == "technical"],
        "difficulty_level": random.choice(["beginner", "intermediate", "advanced"])
    }
    skills_data.append(skill_entry)

# Add non-technical skills
start_index = len(technical_skills)
for i, skill in enumerate(non_technical_skills):
    skill_entry = {
        "skill_id": f"SK{i+start_index+1:03d}",
        "skill_name": skill,
        "skill_type": "soft",
        "related_roles": [role["name"] for role in random.sample(job_roles, min(3, len(job_roles)))] if random.choice([True, False]) else [role["name"] for role in job_roles if role["category"] == "non-technical"],
        "difficulty_level": random.choice(["beginner", "intermediate", "advanced"])
    }
    skills_data.append(skill_entry)

# Write skills dataset
with open("datasets/skills.json", "w") as f:
    json.dump(skills_data, f, indent=2)

# Generate technical questions
technical_questions = []
question_id = 1

# MCQ questions
mcq_questions = [
    {
        "skill_tag": skill,
        "difficulty": random.choice(["easy", "medium", "hard"]),
        "question_text": f"What is a key feature of {skill.replace('_', ' ')}?",
        "options": [
            f"A) Related to {skill}",
            f"B) Unrelated to {skill}",
            f"C) Opposite of {skill}",
            f"D) Synonym of {skill}"
        ],
        "correct_answer": f"A) Related to {skill}",
        "keywords": [skill, "feature", "concept"],
        "ideal_answer": f"{skill.replace('_', ' ').title()} is an important concept in technology that relates to specific methodologies and practices."
    }
    for skill in technical_skills[:50]  # Generate 50 MCQs
]

for q in mcq_questions:
    question = {
        "question_id": f"TQ{question_id:03d}",
        "job_role": random.choice([role["name"] for role in job_roles if role["category"] == "technical"]),
        "skill_tag": q["skill_tag"],
        "difficulty": q["difficulty"],
        "question_text": q["question_text"],
        "options": q["options"],
        "correct_answer": q["correct_answer"],
        "keywords": q["keywords"],
        "ideal_answer": q["ideal_answer"]
    }
    technical_questions.append(question)
    question_id += 1

# Open-ended questions
open_questions = [
    {
        "skill_tag": skill,
        "difficulty": random.choice(["easy", "medium", "hard"]),
        "question_text": f"Explain how {skill.replace('_', ' ')} is used in a professional setting.",
        "options": [],
        "correct_answer": "Open-ended question - evaluated based on response quality",
        "keywords": [skill, "application", "professional use"],
        "ideal_answer": f"An ideal response would describe practical applications of {skill.replace('_', ' ')}, its importance in the field, and examples of how it's implemented in real-world scenarios."
    }
    for skill in technical_skills[50:70]  # Generate 20 open-ended questions
]

for q in open_questions:
    question = {
        "question_id": f"TQ{question_id:03d}",
        "job_role": random.choice([role["name"] for role in job_roles if role["category"] == "technical"]),
        "skill_tag": q["skill_tag"],
        "difficulty": q["difficulty"],
        "question_text": q["question_text"],
        "options": q["options"],
        "correct_answer": q["correct_answer"],
        "keywords": q["keywords"],
        "ideal_answer": q["ideal_answer"]
    }
    technical_questions.append(question)
    question_id += 1

# Write technical questions
with open("datasets/technical/questions/technical_questions.json", "w") as f:
    json.dump(technical_questions, f, indent=2)

# Generate non-technical questions
non_technical_questions = []
question_id = 1

# MCQ questions
nt_mcq_questions = [
    {
        "skill_tag": skill,
        "difficulty": random.choice(["easy", "medium", "hard"]),
        "question_text": f"Which of the following best describes {skill.replace('_', ' ')}?",
        "options": [
            f"A) Related to {skill.replace('_', ' ')}",
            f"B) Unrelated to {skill.replace('_', ' ')}",
            f"C) Opposite of {skill.replace('_', ' ')}",
            f"D) Synonym of {skill.replace('_', ' ')}"
        ],
        "correct_answer": f"A) Related to {skill.replace('_', ' ')}",
        "keywords": [skill, "definition", "concept"],
        "ideal_answer": f"{skill.replace('_', ' ').title()} is an important soft skill that relates to specific interpersonal or professional capabilities."
    }
    for skill in non_technical_skills[:30]  # Generate 30 MCQs
]

for q in nt_mcq_questions:
    question = {
        "question_id": f"NTQ{question_id:03d}",
        "job_role": random.choice([role["name"] for role in job_roles if role["category"] == "non-technical"]),
        "skill_tag": q["skill_tag"],
        "difficulty": q["difficulty"],
        "question_text": q["question_text"],
        "options": q["options"],
        "correct_answer": q["correct_answer"],
        "keywords": q["keywords"],
        "ideal_answer": q["ideal_answer"]
    }
    non_technical_questions.append(question)
    question_id += 1

# Open-ended questions
nt_open_questions = [
    {
        "skill_tag": skill,
        "difficulty": random.choice(["easy", "medium", "hard"]),
        "question_text": f"Describe a situation where you demonstrated {skill.replace('_', ' ')}. What was the outcome?",
        "options": [],
        "correct_answer": "Open-ended question - evaluated based on response quality",
        "keywords": [skill, "demonstration", "experience", "outcome"],
        "ideal_answer": f"An ideal response would include specific examples demonstrating {skill.replace('_', ' ')}, the context of the situation, actions taken, and measurable results achieved."
    }
    for skill in non_technical_skills[30:50]  # Generate 20 open-ended questions
]

for q in nt_open_questions:
    question = {
        "question_id": f"NTQ{question_id:03d}",
        "job_role": random.choice([role["name"] for role in job_roles if role["category"] == "non-technical"]),
        "skill_tag": q["skill_tag"],
        "difficulty": q["difficulty"],
        "question_text": q["question_text"],
        "options": q["options"],
        "correct_answer": q["correct_answer"],
        "keywords": q["keywords"],
        "ideal_answer": q["ideal_answer"]
    }
    non_technical_questions.append(question)
    question_id += 1

# Write non-technical questions
with open("datasets/non_technical/questions/non_technical_questions.json", "w") as f:
    json.dump(non_technical_questions, f, indent=2)

print("Dataset generation completed!")
print(f"Generated {len(job_roles_data)} job roles")
print(f"Generated {len(skills_data)} skills")
print(f"Generated {len(technical_questions)} technical questions")
print(f"Generated {len(non_technical_questions)} non-technical questions")