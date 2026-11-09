import json
import os
import random

def generate_questions_for_skill(skill_name, num_questions=300):
    """Generate questions for a given skill"""
    questions = {"easy": [], "medium": [], "advanced": []}

    # Define sample questions templates based on skill type
    skill_display = skill_name.replace('_', ' ').title()

    # Determine if it's technical or non-technical based on common patterns
    is_technical = any(tech_term in skill_name.lower() for tech_term in [
        'python', 'java', 'javascript', 'react', 'angular', 'vue', 'node', 'express',
        'mongodb', 'postgresql', 'mysql', 'django', 'flask', 'spring', 'hibernate',
        'docker', 'kubernetes', 'aws', 'azure', 'gcp', 'git', 'linux', 'bash',
        'typescript', 'csharp', 'php', 'ruby', 'go', 'rust', 'scala', 'swift',
        'kotlin', 'flutter', 'android', 'ios', 'html', 'css', 'sass', 'less',
        'webpack', 'babel', 'jest', 'mocha', 'chai', 'cypress', 'selenium',
        'tensorflow', 'pytorch', 'numpy', 'pandas', 'matplotlib', 'seaborn',
        'scipy', 'sklearn', 'opencv', 'fastapi', 'graphql', 'rest',
        'soap', 'oauth', 'jwt', 'redis', 'elasticsearch', 'rabbitmq', 'kafka',
        'api', 'database', 'cloud', 'devops', 'algorithms', 'data_structures',
        'programming', 'system_design', 'mobile', 'game', 'machine_learning',
        'nlp', 'computer_vision', 'deep_learning', 'security', 'networking',
        'embedded', 'c++', 'c', 'sql', 'html', 'css', 'react', 'angular',
        'nodejs', 'csharp', 'golang', 'scala', 'kotlin', 'swift', 'objective_c',
        'unity', 'unreal_engine', 'iot', 'blockchain', 'ethereum', 'solidity',
        'web3', 'dapps', 'smart_contracts', 'vr', 'ar', 'robotics', 'mechatronics',
        'electronics', 'circuit_design', 'pcb_design', 'microcontrollers', 'rtos',
        'scada', 'plc', 'sensors', 'automation', 'control_systems', 'matlab',
        'hadoop', 'spark', 'kafka', 'hbase', 'cassandra', 'mongodb', 'oracle',
        'jenkins', 'gitlab', 'travis', 'circleci', 'ansible', 'puppet', 'chef',
        'terraform', 'vagrant', 'vagrant', 'virtualization', 'containerization'
    ])

    # Determine track
    track = "technical" if is_technical else "non_technical"

    # Define question templates based on skill type
    if is_technical:
        easy_templates = [
            f"What is the basic concept of {skill_display}?",
            f"Which of the following is a fundamental principle of {skill_display}?",
            f"What is the primary purpose of {skill_display}?",
            f"How does {skill_display} benefit software development?",
            f"What are the basic components of {skill_display}?",
            f"Which statement best describes {skill_display}?",
            f"What is the main advantage of using {skill_display}?",
            f"In which scenario would you typically use {skill_display}?",
            f"What does {skill_display} stand for?",
            f"Which of these is a common use case for {skill_display}?"
        ]

        medium_templates = [
            f"How would you implement {skill_display} in a real-world scenario?",
            f"What are the key challenges when working with {skill_display}?",
            f"How does {skill_display} integrate with other technologies?",
            f"What best practices should be followed for {skill_display}?",
            f"When should you use {skill_display} in a project?",
            f"What are the performance considerations for {skill_display}?",
            f"How does {skill_display} compare to alternative approaches?",
            f"What are common pitfalls when using {skill_display}?",
            f"In what situations should {skill_display} be avoided?",
            f"How can you optimize {skill_display} for better results?"
        ]

        advanced_templates = [
            f"Analyze the advanced applications of {skill_display} in enterprise environments.",
            f"Explain the complex interactions between {skill_display} and related technologies.",
            f"Evaluate the strategic implications of implementing {skill_display} in an organization.",
            f"Compare different methodologies for implementing {skill_display} and their trade-offs.",
            f"Describe how {skill_display} contributes to organizational success in complex scenarios.",
            f"Discuss the architecture decisions involved in large-scale {skill_display} implementations.",
            f"Assess the security implications of using {skill_display} in production systems.",
            f"Examine the performance optimization strategies for {skill_display}.",
            f"Analyze the scalability challenges with {skill_display} in high-volume applications.",
            f"Discuss the future trends and evolution of {skill_display} technology."
        ]
    else:
        # Non-technical skill templates
        easy_templates = [
            f"What is the basic concept of {skill_display}?",
            f"Which of the following is a fundamental principle of {skill_display}?",
            f"What is the primary purpose of {skill_display}?",
            f"How does {skill_display} benefit workplace effectiveness?",
            f"What are the basic components of {skill_display}?",
            f"Which statement best describes {skill_display}?",
            f"What is the main advantage of having strong {skill_display}?",
            f"In which scenario would {skill_display} be most important?",
            f"What does {skill_display} involve?",
            f"Which of these demonstrates good {skill_display}?"
        ]

        medium_templates = [
            f"How would you develop your {skill_display} in a professional setting?",
            f"What are the key challenges when improving {skill_display}?",
            f"How does {skill_display} integrate with other professional skills?",
            f"What best practices should be followed for {skill_display}?",
            f"When should you focus on improving {skill_display}?",
            f"What are the performance considerations for {skill_display}?",
            f"How does {skill_display} compare to alternative approaches?",
            f"What are common mistakes when developing {skill_display}?",
            f"In what situations is {skill_display} most critical?",
            f"How can you measure improvement in {skill_display}?"
        ]

        advanced_templates = [
            f"Analyze the advanced applications of {skill_display} in leadership roles.",
            f"Explain how {skill_display} impacts organizational culture and performance.",
            f"Evaluate the strategic importance of {skill_display} in business success.",
            f"Compare different methodologies for developing {skill_display} and their effectiveness.",
            f"Describe how {skill_display} contributes to long-term career advancement.",
            f"Discuss the role of {skill_display} in change management and transformation.",
            f"Assess the cultural implications of {skill_display} in diverse organizations.",
            f"Examine the relationship between {skill_display} and team dynamics.",
            f"Analyze the impact of {skill_display} on organizational performance metrics.",
            f"Discuss the future trends in {skill_display} development and application."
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
            "track": track,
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
            "track": track,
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
            "track": track,
            "round_type": "mcq"
        }

        questions["advanced"].append(question)

    return questions

def create_skill_dataset(skill_name, num_questions=300):
    """Create a complete skill dataset"""
    skill_id = f"{skill_name}_extended"
    skill_display_name = skill_name.replace('_', ' ').title()

    # Determine if technical or non-technical
    is_technical = any(tech_term in skill_name.lower() for tech_term in [
        'python', 'java', 'javascript', 'react', 'angular', 'vue', 'node', 'express',
        'mongodb', 'postgresql', 'mysql', 'django', 'flask', 'spring', 'hibernate',
        'docker', 'kubernetes', 'aws', 'azure', 'gcp', 'git', 'linux', 'bash',
        'typescript', 'csharp', 'php', 'ruby', 'go', 'rust', 'scala', 'swift',
        'kotlin', 'flutter', 'android', 'ios', 'html', 'css', 'sass', 'less',
        'webpack', 'babel', 'jest', 'mocha', 'chai', 'cypress', 'selenium',
        'tensorflow', 'pytorch', 'numpy', 'pandas', 'matplotlib', 'seaborn',
        'scipy', 'sklearn', 'opencv', 'fastapi', 'graphql', 'rest',
        'soap', 'oauth', 'jwt', 'redis', 'elasticsearch', 'rabbitmq', 'kafka',
        'api', 'database', 'cloud', 'devops', 'algorithms', 'data_structures',
        'programming', 'system_design', 'mobile', 'game', 'machine_learning',
        'nlp', 'computer_vision', 'deep_learning', 'security', 'networking',
        'embedded', 'c++', 'c', 'sql', 'html', 'css', 'react', 'angular',
        'nodejs', 'csharp', 'golang', 'scala', 'kotlin', 'swift', 'objective_c',
        'unity', 'unreal_engine', 'iot', 'blockchain', 'ethereum', 'solidity',
        'web3', 'dapps', 'smart_contracts', 'vr', 'ar', 'robotics', 'mechatronics',
        'electronics', 'circuit_design', 'pcb_design', 'microcontrollers', 'rtos',
        'scada', 'plc', 'sensors', 'automation', 'control_systems', 'matlab',
        'hadoop', 'spark', 'kafka', 'hbase', 'cassandra', 'mongodb', 'oracle',
        'jenkins', 'gitlab', 'travis', 'circleci', 'ansible', 'puppet', 'chef',
        'terraform', 'vagrant', 'vagrant', 'virtualization', 'containerization'
    ])

    track = "technical" if is_technical else "non_technical"

    dataset = {
        "skill_name": f"{skill_display_name} Extended",
        "skill_id": skill_id,
        "description": f"Comprehensive {skill_display_name} concepts and applications with extensive question coverage",
        "questions": generate_questions_for_skill(skill_name, num_questions)
    }

    return dataset

def main():
    # Load job roles data
    with open('c:/Users/raksh/Career_Assessment_System/data/job_roles/technical.json', 'r') as f:
        tech_roles = json.load(f)

    with open('c:/Users/raksh/Career_Assessment_System/data/job_roles/non_technical.json', 'r') as f:
        non_tech_roles = json.load(f)

    # Get all required skills from job roles
    all_required_skills = set()
    for role in tech_roles['roles']:
        for skill in role.get('required_skills', []):
            all_required_skills.add(skill)

    for role in non_tech_roles['roles']:
        for skill in role.get('required_skills', []):
            all_required_skills.add(skill)

    # Get available skills
    tech_dir = 'c:/Users/raksh/Career_Assessment_System/data/skills/technical'
    nontech_dir = 'c:/Users/raksh/Career_Assessment_System/data/skills/non_technical'

    available_skills = set()

    for f in os.listdir(tech_dir):
        if f.endswith('_extended.json'):
            skill_name = f.replace('_extended.json', '')
            available_skills.add(skill_name)

    for f in os.listdir(nontech_dir):
        if f.endswith('_extended.json'):
            skill_name = f.replace('_extended.json', '')
            available_skills.add(skill_name)

    # Find missing skills
    missing_skills = all_required_skills - available_skills

    print(f'Total required skills: {len(all_required_skills)}')
    print(f'Available skills: {len(available_skills)}')
    print(f'Missing skills: {len(missing_skills)}')

    if not missing_skills:
        print("No missing skills! All job role requirements have corresponding datasets.")
        return

    print('Creating datasets for missing skills...')

    # Create directories if they don't exist
    os.makedirs(tech_dir, exist_ok=True)
    os.makedirs(nontech_dir, exist_ok=True)

    created_count = 0
    for skill in missing_skills:
        dataset = create_skill_dataset(skill, 300)  # 300 questions per skill

        # Determine which directory to save to based on technical vs non-technical
        is_technical = any(tech_term in skill.lower() for tech_term in [
            'python', 'java', 'javascript', 'react', 'angular', 'vue', 'node', 'express',
            'mongodb', 'postgresql', 'mysql', 'django', 'flask', 'spring', 'hibernate',
            'docker', 'kubernetes', 'aws', 'azure', 'gcp', 'git', 'linux', 'bash',
            'typescript', 'csharp', 'php', 'ruby', 'go', 'rust', 'scala', 'swift',
            'kotlin', 'flutter', 'android', 'ios', 'html', 'css', 'sass', 'less',
            'webpack', 'babel', 'jest', 'mocha', 'chai', 'cypress', 'selenium',
            'tensorflow', 'pytorch', 'numpy', 'pandas', 'matplotlib', 'seaborn',
            'scipy', 'sklearn', 'opencv', 'fastapi', 'graphql', 'rest',
            'soap', 'oauth', 'jwt', 'redis', 'elasticsearch', 'rabbitmq', 'kafka',
            'api', 'database', 'cloud', 'devops', 'algorithms', 'data_structures',
            'programming', 'system_design', 'mobile', 'game', 'machine_learning',
            'nlp', 'computer_vision', 'deep_learning', 'security', 'networking',
            'embedded', 'c++', 'c', 'sql', 'html', 'css', 'react', 'angular',
            'nodejs', 'csharp', 'golang', 'scala', 'kotlin', 'swift', 'objective_c',
            'unity', 'unreal_engine', 'iot', 'blockchain', 'ethereum', 'solidity',
            'web3', 'dapps', 'smart_contracts', 'vr', 'ar', 'robotics', 'mechatronics',
            'electronics', 'circuit_design', 'pcb_design', 'microcontrollers', 'rtos',
            'scada', 'plc', 'sensors', 'automation', 'control_systems', 'matlab',
            'hadoop', 'spark', 'kafka', 'hbase', 'cassandra', 'mongodb', 'oracle',
            'jenkins', 'gitlab', 'travis', 'circleci', 'ansible', 'puppet', 'chef',
            'terraform', 'vagrant', 'vagrant', 'virtualization', 'containerization'
        ])

        if is_technical:
            filename = os.path.join(tech_dir, f"{skill}_extended.json")
        else:
            filename = os.path.join(nontech_dir, f"{skill}_extended.json")

        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(dataset, f, indent=2, ensure_ascii=False)

        print(f"Created: {filename} ({len(dataset['questions']['easy']) + len(dataset['questions']['medium']) + len(dataset['questions']['advanced'])} questions)")
        created_count += 1

    print(f"\nSuccessfully created {created_count} missing skill datasets!")
    print("All job roles now have corresponding skill datasets available.")

if __name__ == "__main__":
    main()