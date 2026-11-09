import os
import json
import random
import re
from collections import defaultdict

# Create skills directory if it doesn't exist
os.makedirs('data/skills', exist_ok=True)

# Load job roles
def load_job_roles():
    with open('data/job_roles/technical.json', 'r') as f:
        technical_roles = json.load(f)['roles']
    with open('data/job_roles/non_technical.json', 'r') as f:
        non_technical_roles = json.load(f)['roles']
    return technical_roles + non_technical_roles

# Sanitize filename
def sanitize_filename(name):
    # Replace any non-alphanumeric characters (except underscore) with underscore
    sanitized = re.sub(r'[^a-zA-Z0-9_]', '_', name.lower())
    # Remove multiple consecutive underscores
    sanitized = re.sub(r'_+', '_', sanitized)
    # Remove leading/trailing underscores
    sanitized = sanitized.strip('_')
    return sanitized

# Generate a comprehensive list of skills
def generate_skills_for_role(role, count=400):
    # Prefixes for skills
    prefixes = [
        'Advanced', 'Expert', 'Professional', 'Master', 'Specialized',
        'Certified', 'Senior', 'Lead', 'Principal', 'Distinguished',
        'Strategic', 'Innovative', 'Comprehensive', 'Integrated'
    ]

    # Core technologies and domains
    technologies = [
        'Python', 'JavaScript', 'Java', 'C++', 'C#', 'Go', 'Rust', 'Swift', 'Kotlin',
        'React', 'Angular', 'Vue', 'Node.js', 'Express', 'Django', 'Flask',
        'AWS', 'Azure', 'GCP', 'Docker', 'Kubernetes', 'Terraform',
        'SQL', 'MongoDB', 'PostgreSQL', 'Redis', 'Elasticsearch',
        'TensorFlow', 'PyTorch', 'Scikit-learn', 'Pandas', 'NumPy',
        'Git', 'Jenkins', 'CI/CD', 'Agile', 'Scrum',
        'DevOps', 'Microservices', 'RESTful APIs', 'GraphQL',
        'Machine Learning', 'Deep Learning', 'NLP', 'Computer Vision',
        'Data Analysis', 'Business Intelligence', 'Data Engineering',
        'Cybersecurity', 'Network Security', 'Application Security',
        'Cloud Computing', 'Serverless', 'IoT', 'Blockchain'
    ]

    # Skill categories
    categories = [
        'Development', 'Programming', 'Design', 'Architecture', 'Analysis',
        'Testing', 'Deployment', 'Security', 'Performance', 'Optimization',
        'Management', 'Strategy', 'Implementation', 'Integration', 'Maintenance',
        'Troubleshooting', 'Monitoring', 'Automation', 'Configuration'
    ]

    # Specializations
    specializations = [
        'Algorithms', 'Data Structures', 'System Design', 'Database Design',
        'API Development', 'Microservices', 'Cloud Computing', 'DevOps',
        'Machine Learning', 'Deep Learning', 'Natural Language Processing',
        'Computer Vision', 'Data Analysis', 'Business Intelligence',
        'Cybersecurity', 'Network Security', 'Application Security',
        'Performance Optimization', 'Scalability', 'Reliability'
    ]

    skills = []
    for i in range(count):
        prefix = random.choice(prefixes)
        tech = random.choice(technologies)
        category = random.choice(categories)
        spec = random.choice(specializations)

        # Create skill name with role context
        skill_name = f"{prefix} {tech} {category} {spec} for {role}"
        skills.append(skill_name)

    return skills

# Generate questions for a skill
def generate_questions(skill_name, count=500):
    questions = []

    # Question templates
    templates = [
        "What is the concept of {topic} and how is it applied in {skill}?",
        "Explain the implementation of {topic} in the context of {skill}.",
        "How would you optimize {topic} for better performance in {skill}?",
        "What are the advantages and disadvantages of using {topic} in {skill}?",
        "Describe a real-world scenario where {topic} is essential in {skill}.",
        "How would you troubleshoot common issues with {topic} in {skill}?",
        "Compare and contrast {topic} with alternative approaches in {skill}.",
        "What best practices should be followed when implementing {topic} in {skill}?",
        "How does {topic} integrate with other components in {skill}?",
        "What security considerations are important when using {topic} in {skill}?",
        "Explain the architecture of {topic} in {skill}.",
        "How would you scale {topic} in {skill} to handle increased load?",
        "What are the common pitfalls when working with {topic} in {skill}?",
        "How do you ensure code quality when implementing {topic} in {skill}?",
        "What testing strategies would you use for {topic} in {skill}?"
    ]

    # Topics related to the skill
    topics = [
        "algorithms", "data structures", "design patterns", "architecture",
        "performance optimization", "security", "testing", "deployment",
        "monitoring", "scalability", "maintainability", "documentation",
        "error handling", "debugging", "code review", "version control",
        "continuous integration", "continuous deployment", "microservices",
        "database design", "API development", "cloud infrastructure"
    ]

    for i in range(count):
        template = random.choice(templates)
        topic = random.choice(topics)

        question_text = template.format(topic=topic, skill=skill_name)

        # Generate options
        options = [
            f"Option A: Comprehensive approach to {topic} in {skill_name}",
            f"Option B: Basic implementation of {topic} in {skill_name}",
            f"Option C: Advanced technique for {topic} in {skill_name}",
            f"Option D: Alternative method for {topic} in {skill_name}"
        ]

        question = {
            "id": f"{sanitize_filename(skill_name)}-{i+1}",
            "question": question_text,
            "options": options,
            "correct_answer": random.randint(0, 3),
            "explanation": f"This question tests understanding of {topic} in the context of {skill_name}."
        }
        questions.append(question)

    return questions

# Create a skill file
def create_skill_file(skill_name, job_roles):
    # Distribute questions across difficulty levels
    total_questions = 500
    questions = generate_questions(skill_name, total_questions)

    # Split questions into levels (easy, medium, advanced)
    questions_per_level = total_questions // 3
    easy_questions = questions[:questions_per_level]
    medium_questions = questions[questions_per_level:2*questions_per_level]
    advanced_questions = questions[2*questions_per_level:]

    skill_data = {
        "skill": skill_name,
        "description": f"Comprehensive skill in {skill_name} covering fundamental to advanced concepts",
        "job_roles": job_roles,
        "questions": {
            "easy": easy_questions,
            "medium": medium_questions,
            "advanced": advanced_questions
        }
    }

    # Sanitize filename
    filename = f"data/skills/{sanitize_filename(skill_name)}.json"

    # Write to file
    with open(filename, 'w') as f:
        json.dump(skill_data, f, indent=2)

    print(f"Created skill file: {filename}")
    return filename

# Main function to expand datasets
def expand_datasets():
    print("Loading job roles...")
    all_job_roles = load_job_roles()
    print(f"Total job roles: {len(all_job_roles)}")

    # For each job role, generate 400 skills
    skills_per_role = 400
    total_skills = len(all_job_roles) * skills_per_role
    print(f"Generating {total_skills} skills across {len(all_job_roles)} job roles...")

    # Track created skills to avoid duplicates
    skill_to_roles = defaultdict(list)

    # Generate skills for each role
    for idx, role in enumerate(all_job_roles):
        print(f"Processing role {idx+1}/{len(all_job_roles)}: {role}")
        skills = generate_skills_for_role(role, skills_per_role)

        for skill in skills:
            # Add role to the skill's role list
            skill_to_roles[skill].append(role)

    # Create skill files
    total_skills = len(skill_to_roles)
    print(f"Creating {total_skills} unique skill files...")

    created_count = 0
    for skill, roles in skill_to_roles.items():
        try:
            create_skill_file(skill, roles)
            created_count += 1
            if created_count % 100 == 0:
                print(f"Created {created_count}/{total_skills} skill files...")
        except Exception as e:
            print(f"Error creating skill file for {skill}: {e}")

    print(f"Finished creating {created_count} skill files.")

    # Verification
    print("\nVerification:")
    print(f"Total job roles: {len(all_job_roles)}")
    print(f"Total unique skills created: {len(skill_to_roles)}")

    # Sample verification
    sample_roles = random.sample(all_job_roles, min(5, len(all_job_roles)))
    for role in sample_roles:
        role_skills = [skill for skill, roles in skill_to_roles.items() if role in roles]
        print(f"{role}: {len(role_skills)} associated skills")

if __name__ == "__main__":
    expand_datasets()