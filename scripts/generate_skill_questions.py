import json
import os
import random
import re

# Technical skills
technical_skills = [
    "Python", "Java", "JavaScript", "C++", "C#", "Ruby", "PHP", "Swift", "Kotlin", "Go",
    "Rust", "Scala", "Haskell", "SQL", "NoSQL", "MongoDB", "PostgreSQL", "MySQL", "Redis",
    "Docker", "Kubernetes", "AWS", "Azure", "GCP", "Linux", "Git", "Jenkins", "Ansible",
    "Terraform", "Machine Learning", "Deep Learning", "Natural Language Processing",
    "Computer Vision", "Neural Networks", "TensorFlow", "PyTorch", "Data Science",
    "Data Analysis", "Data Visualization", "Pandas", "NumPy", "Scikit-learn", "React",
    "Vue.js", "Angular", "Node.js", "HTML", "CSS", "REST APIs", "GraphQL", "Microservices",
    "Blockchain", "Cybersecurity", "Network Security", "Encryption", "DevOps", "CI/CD"
]

# Non-technical skills
non_technical_skills = [
    "Communication", "Leadership", "Project Management", "Team Management",
    "Risk Management", "Problem Solving", "Critical Thinking", "Decision Making",
    "Time Management", "Organization", "Planning", "Strategic Thinking",
    "Negotiation", "Conflict Resolution", "Emotional Intelligence", "Adaptability",
    "Creativity", "Innovation", "Customer Service", "Sales", "Marketing",
    "Market Research", "Data Analysis", "Financial Management", "Budgeting",
    "Public Speaking", "Presentation Skills", "Writing", "Editing",
    "Research", "Analytical Skills", "Attention to Detail", "Multitasking",
    "Collaboration", "Networking", "Mentoring", "Coaching", "Training",
    "Event Planning", "Crisis Management", "Change Management", "Process Improvement",
    "Quality Assurance", "Performance Management", "Talent Acquisition",
    "Employee Relations", "Compensation & Benefits", "HR Policies", "Compliance",
    "Business Development", "Partnership Management", "Client Relations",
    "Stakeholder Management", "Vendor Management", "Contract Negotiation"
]

# Job role mappings
technical_job_roles = [
    "Software Engineer", "Data Scientist", "DevOps Engineer", "System Administrator",
    "Database Administrator", "Frontend Developer", "Backend Developer",
    "Full Stack Developer", "Machine Learning Engineer", "AI Engineer",
    "Cloud Architect", "Security Engineer", "Network Engineer", "Mobile Developer",
    "Game Developer", "Embedded Systems Engineer", "Blockchain Developer",
    "QA Engineer", "Site Reliability Engineer", "Technical Lead"
]

non_technical_job_roles = [
    "Project Manager", "Business Analyst", "Marketing Manager", "HR Manager",
    "Sales Manager", "Product Manager", "Operations Manager", "Financial Analyst",
    "Customer Success Manager", "Business Development Manager", "Content Manager",
    "Brand Manager", "Public Relations Manager", "Recruitment Specialist",
    "Training Coordinator", "Administrative Assistant", "Executive Assistant",
    "Office Manager", "Event Coordinator", "Social Media Manager"
]

def sanitize_filename(name):
    """Convert skill name to a valid filename"""
    # Replace special characters with underscores
    sanitized = re.sub(r'[^\w\s-]', '_', name)
    # Replace spaces with underscores
    sanitized = re.sub(r'\s+', '_', sanitized)
    # Convert to lowercase
    sanitized = sanitized.lower()
    return sanitized

def generate_questions_for_skill(skill_name, difficulty, count):
    """Generate a specified number of questions for a skill at a given difficulty level"""
    questions = []

    # Question templates for different types
    if difficulty == "easy":
        question_templates = [
            f"What are the advantages and disadvantages of using {skill_name}?",
            f"When would you choose {skill_name} over alternative approaches?",
            f"How would you implement {skill_name} in a real-world scenario?",
            f"Explain the concept of {skill_name} and provide an example.",
            f"What is the purpose of {skill_name} in this context?",
            f"Describe a situation where {skill_name} would be beneficial.",
            f"What are the key features of {skill_name}?",
            f"How does {skill_name} differ from similar concepts?",
            f"What are common mistakes when using {skill_name}?",
            f"Why is {skill_name} important in modern practices?"
        ]

        for i in range(count):
            question_id = f"{skill_name.lower()[:2]}-{difficulty[0]}-{i+1}"
            question_text = random.choice(question_templates)

            questions.append({
                "id": question_id,
                "question": question_text,
                "options": [
                    f"Option A for {skill_name} question #{i+1}",
                    f"Option B for {skill_name} question #{i+1}",
                    f"Option C for {skill_name} question #{i+1}",
                    f"Option D for {skill_name} question #{i+1}"
                ],
                "correct_answer": random.randint(0, 3)
            })
    else:  # medium or advanced
        question_templates = [
            f"Describe a complex scenario where {skill_name} would be applied. What challenges might arise?",
            f"How would you optimize the use of {skill_name} in a large-scale environment?",
            f"Explain how {skill_name} integrates with other technologies or methodologies.",
            f"What are the potential risks of misusing {skill_name} and how can they be mitigated?",
            f"Compare and contrast {skill_name} with alternative approaches. When would you choose each?",
            f"How would you troubleshoot common issues with {skill_name}?",
            f"Describe best practices for implementing {skill_name} in an enterprise setting.",
            f"What are the future trends in {skill_name} and how might they impact current practices?",
            f"How would you measure the effectiveness of {skill_name} in achieving business objectives?",
            f"Explain the advanced features of {skill_name} and provide use cases."
        ]

        for i in range(count):
            question_id = f"{skill_name.lower()[:2]}-{difficulty[0]}-{i+1}"
            question_text = random.choice(question_templates)

            questions.append({
                "id": question_id,
                "question": question_text,
                "options": [
                    f"Option A for {skill_name} question #{i+1}",
                    f"Option B for {skill_name} question #{i+1}",
                    f"Option C for {skill_name} question #{i+1}",
                    f"Option D for {skill_name} question #{i+1}"
                ],
                "correct_answer": random.randint(0, 3)
            })

    return questions

def generate_open_ended_questions_for_skill(skill_name, difficulty, count):
    """Generate open-ended questions for non-technical skills"""
    questions = []

    if difficulty == "easy":
        question_templates = [
            f"Describe a time when you used {skill_name} to solve a problem. What was the outcome?",
            f"How do you typically approach situations requiring {skill_name}?",
            f"What are the key elements of effective {skill_name}?",
            f"Give an example of when {skill_name} helped you achieve a goal."
        ]
    elif difficulty == "medium":
        question_templates = [
            f"Tell me about a challenging situation where {skill_name} was critical to success. How did you handle it?",
            f"How do you adapt your {skill_name} approach for different audiences or situations?",
            f"Describe a time when you had to improve your {skill_name}. What steps did you take?",
            f"How do you measure the effectiveness of your {skill_name} in achieving results?"
        ]
    else:  # advanced
        question_templates = [
            f"Describe a complex scenario where {skill_name} was essential to resolving a major challenge. What was your strategy?",
            f"How have you mentored others in developing their {skill_name}? What approaches have been most effective?",
            f"Explain how you've integrated {skill_name} into organizational processes to drive improvement.",
            f"Describe an innovative approach you've used to enhance {skill_name} in your team or organization."
        ]

    for i in range(count):
        question_id = f"{skill_name.lower()[:2]}-{difficulty[0]}-{i+1}"
        question_text = random.choice(question_templates)

        questions.append({
            "id": question_id,
            "question": question_text,
            "type": "open-ended",
            "correct_answer": f"This is a sample answer for the {skill_name} question. A comprehensive response would demonstrate understanding of {skill_name} principles and their practical application."
        })

    return questions

def create_skill_file(skill_name, is_technical=True):
    """Create a JSON file for a skill with 20-25 questions per level"""
    # Determine job roles for this skill
    if is_technical:
        # Technical skills map to technical job roles
        job_roles = random.sample(technical_job_roles, min(5, len(technical_job_roles)))
        description = f"Comprehensive knowledge and application of {skill_name} in technical contexts"
    else:
        # Non-technical skills map to non-technical job roles
        job_roles = random.sample(non_technical_job_roles, min(5, len(non_technical_job_roles)))
        description = f"Effective application of {skill_name} in professional and organizational settings"

    # Generate questions (20-25 per level)
    easy_count = random.randint(20, 25)
    medium_count = random.randint(20, 25)
    advanced_count = random.randint(20, 25)

    if is_technical:
        easy_questions = generate_questions_for_skill(skill_name, "easy", easy_count)
        medium_questions = generate_questions_for_skill(skill_name, "medium", medium_count)
        advanced_questions = generate_questions_for_skill(skill_name, "advanced", advanced_count)
    else:
        easy_questions = generate_open_ended_questions_for_skill(skill_name, "easy", easy_count)
        medium_questions = generate_open_ended_questions_for_skill(skill_name, "medium", medium_count)
        advanced_questions = generate_open_ended_questions_for_skill(skill_name, "advanced", advanced_count)

    skill_data = {
        "skill": skill_name,
        "description": description,
        "job_roles": job_roles,
        "questions": {
            "easy": easy_questions,
            "medium": medium_questions,
            "advanced": advanced_questions
        }
    }

    # Create filename
    filename = sanitize_filename(skill_name) + ".json"
    filepath = os.path.join("../data/skills", filename)

    # Write to file
    with open(filepath, 'w') as f:
        json.dump(skill_data, f, indent=2)

    print(f"Created {filepath} with {easy_count} easy, {medium_count} medium, and {advanced_count} advanced questions")

def main():
    # Create data/skills directory if it doesn't exist
    os.makedirs("../data/skills", exist_ok=True)

    # Generate files for technical skills
    for skill in technical_skills:
        create_skill_file(skill, is_technical=True)

    # Generate files for non-technical skills
    for skill in non_technical_skills:
        create_skill_file(skill, is_technical=False)

    print("Skill files generation complete!")

if __name__ == "__main__":
    main()