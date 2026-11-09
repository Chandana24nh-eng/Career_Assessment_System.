from flask import Blueprint, jsonify, request
import random
import json
import os

bp = Blueprint('chatbot', __name__, url_prefix='/api/chatbot')

# Simple chatbot responses
responses = {
    'greeting': [
        "Hello! I'm your career assessment assistant. How can I help you today?",
        "Hi there! I'm here to help you with your career development. What would you like to know?",
        "Welcome! I can help you understand your assessment results and suggest career paths."
    ],
    'skills': [
        "Based on your assessment, you have strong skills in Python and JavaScript. Consider focusing on full-stack development roles.",
        "Your communication skills are excellent! You might want to consider project management or leadership roles.",
        "I noticed you scored well in data analysis. Data scientist or business analyst roles might be a good fit."
    ],
    'jobs': [
        "Based on your skills, I recommend looking into Software Engineer, Data Analyst, or Product Manager roles.",
        "Your skill set aligns well with Full Stack Developer and DevOps Engineer positions.",
        "Considering your strengths, you might excel in roles like Technical Lead or Engineering Manager."
    ],
    'improvement': [
        "To improve your skills, I suggest taking online courses and working on personal projects.",
        "Practice coding challenges daily and contribute to open-source projects to enhance your skills.",
        "Join professional communities and attend workshops to stay updated with industry trends."
    ],
    'default': [
        "I can help you understand your assessment results, suggest career paths, and recommend skill improvements. Try asking about:\n- Assessment structure\n- Technical vs non-technical assessments\n- Job matches for your skills\n- Skill improvement recommendations",
        "Ask me about suitable job roles, skills to improve, or learning resources. For example:\n- 'What jobs match my skills in Java?'\n- 'Tell me about Data Analyst roles'\n- 'How is the assessment structured?'",
        "I'm here to guide you in your career development journey. You can ask me about:\n- Assessment format (easy, medium, advanced levels)\n- Technical coding assessments\n- Non-technical soft skills assessments\n- Career recommendations based on your skills"
    ]
}

def get_chatbot_response(message, context=None):
    """Generate a chatbot response based on the user message and context"""
    message = message.lower()

    # Check if the message is outside the career scope
    career_related_keywords = ['career', 'job', 'skill', 'assessment', 'role', 'position', 'interview', 'resume', 'cv', 'profile', 'qualification', 'experience', 'qualification', 'field', 'industry', 'profession', 'employment', 'hire', 'recruit', 'talent', 'candidate', 'applicant', 'hiring', 'recruiting', 'work', 'company', 'salary', 'package', 'benefits', 'growth', 'promotion', 'advancement', 'path', 'development', 'training', 'learning', 'education', 'course', 'certification', 'tech', 'technology', 'programming', 'coding', 'software', 'developer', 'engineer', 'analyst', 'manager', 'leader', 'project', 'product', 'data', 'design', 'marketing', 'sales', 'finance', 'hr', 'human resources', 'marketing', 'business', 'strategy', 'consultant', 'consulting']

    # Check if message contains career-related keywords
    is_career_related = any(keyword in message for keyword in career_related_keywords)

    # If message is not career-related, return a focused response
    if not is_career_related and len(message.strip()) > 0:
        return "I can only help with career-related questions. I can assist you with questions about job roles, skills assessment, career paths, and professional development. Please ask career-focused questions."

    # Check for job role skill requirements queries
    job_roles_keywords = ['software engineer', 'data analyst', 'product manager', 'project manager', 'data scientist', 'ui/ux designer', 'devops engineer', 'full stack developer', 'backend developer', 'frontend developer', 'qa engineer', 'business analyst', 'hr manager', 'marketing manager', 'sales manager', 'financial analyst', 'cybersecurity analyst', 'cloud engineer', 'machine learning engineer', 'system architect', 'technical lead', 'engineering manager', 'scrum master', 'product owner']

    for job_role in job_roles_keywords:
        if job_role in message:
            # Return skills required for the job role
            skills_mapping = {
                'software engineer': ['Python', 'JavaScript', 'Java', 'C++', 'Data Structures', 'Algorithms', 'System Design', 'Git', 'SQL', 'Testing'],
                'data analyst': ['SQL', 'Python', 'R', 'Excel', 'Statistics', 'Data Visualization', 'Power BI', 'Tableau', 'Pandas', 'Communication'],
                'product manager': ['Leadership', 'Communication', 'Strategic Thinking', 'User Research', 'Product Design', 'Agile Methodology', 'Data Analysis', 'Stakeholder Management', 'Project Management'],
                'project manager': ['Project Planning', 'Leadership', 'Communication', 'Risk Management', 'Budget Management', 'Team Management', 'Agile/Scrum', 'Stakeholder Management', 'Time Management'],
                'data scientist': ['Python', 'R', 'Statistics', 'Machine Learning', 'SQL', 'Data Visualization', 'Deep Learning', 'Pandas', 'NumPy', 'Communication'],
                'ui/ux designer': ['User Research', 'Prototyping', 'UI Design', 'UX Design', 'Figma', 'Adobe XD', 'User Testing', 'Information Architecture', 'Interaction Design'],
                'devops engineer': ['Docker', 'Kubernetes', 'AWS', 'Azure', 'CI/CD', 'Linux', 'Terraform', 'Monitoring', 'Scripting', 'Cloud Architecture'],
                'full stack developer': ['JavaScript', 'React', 'Node.js', 'Python', 'Django', 'SQL', 'HTML', 'CSS', 'REST APIs', 'Database Design'],
                'backend developer': ['Python', 'Java', 'Node.js', 'C#', 'SQL', 'NoSQL', 'REST APIs', 'Microservices', 'Database Design', 'System Architecture'],
                'frontend developer': ['JavaScript', 'React', 'Vue', 'Angular', 'HTML', 'CSS', 'TypeScript', 'Responsive Design', 'CSS Frameworks', 'API Integration'],
                'qa engineer': ['Testing', 'Automation', 'Selenium', 'JIRA', 'Manual Testing', 'Test Planning', 'Bug Tracking', 'Performance Testing', 'Security Testing', 'Agile Methodology'],
                'business analyst': ['Requirements Analysis', 'Process Modeling', 'Stakeholder Management', 'Data Analysis', 'Documentation', 'Communication', 'SQL', 'Agile Methodology', 'Project Management'],
                'hr manager': ['Recruitment', 'Employee Relations', 'Performance Management', 'Compensation', 'Training', 'Compliance', 'Communication', 'Conflict Resolution', 'HR Policies'],
                'marketing manager': ['Digital Marketing', 'Content Strategy', 'SEO/SEM', 'Social Media', 'Analytics', 'Brand Management', 'Campaign Management', 'Market Research', 'Communication'],
                'sales manager': ['Sales Strategy', 'Lead Generation', 'Relationship Building', 'Negotiation', 'CRM', 'Forecasting', 'Team Management', 'Market Analysis', 'Communication'],
                'financial analyst': ['Financial Modeling', 'Excel', 'Data Analysis', 'Accounting', 'Forecasting', 'Budgeting', 'Valuation', 'Market Research', 'PowerPoint', 'Communication'],
                'cybersecurity analyst': ['Network Security', 'Risk Assessment', 'Incident Response', 'SIEM', 'Vulnerability Assessment', 'Firewalls', 'Encryption', 'Compliance', 'Threat Analysis'],
                'cloud engineer': ['AWS', 'Azure', 'GCP', 'Docker', 'Kubernetes', 'Terraform', 'CI/CD', 'Monitoring', 'Serverless', 'Cloud Architecture'],
                'machine learning engineer': ['Python', 'Machine Learning', 'Deep Learning', 'TensorFlow', 'PyTorch', 'Data Preprocessing', 'Model Deployment', 'Statistics', 'NLP', 'Computer Vision'],
                'system architect': ['System Design', 'Microservices', 'Cloud Architecture', 'Security', 'Performance', 'Scalability', 'Database Design', 'Integration', 'Documentation'],
                'technical lead': ['Technical Leadership', 'Team Management', 'Architecture', 'Code Review', 'Mentoring', 'Agile Methodology', 'System Design', 'Problem Solving'],
                'engineering manager': ['Team Management', 'Technical Leadership', 'Project Planning', 'Hiring', 'Performance Management', 'Strategic Planning', 'Stakeholder Management'],
                'scrum master': ['Agile Methodology', 'Scrum Framework', 'Facilitation', 'Coaching', 'Sprint Planning', 'Stakeholder Management', 'Conflict Resolution', 'Continuous Improvement'],
                'product owner': ['Product Strategy', 'Requirements Management', 'Stakeholder Management', 'Agile Methodology', 'User Stories', 'Prioritization', 'Market Analysis', 'Communication']
            }

            required_skills = skills_mapping.get(job_role, ['Not specified'])
            return f"Skills required for {job_role.title()} role:\n- " + "\n- ".join(required_skills)

    # Check for skill-specific queries using the skills dataset
    skills_dataset_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'data', 'skills.json')
    try:
        with open(skills_dataset_path, 'r') as f:
            skills_data = json.load(f)

        # Extract skill names from the dataset
        skill_names = [skill['skill_name'].lower() for skill in skills_data]

        # Check if the message contains a skill name from the dataset
        for skill in skill_names:
            if skill in message:
                # Find the skill in the dataset
                skill_info = next((s for s in skills_data if s['skill_name'].lower() == skill), None)
                if skill_info:
                    skill_name = skill_info['skill_name']
                    skill_type = skill_info['skill_type']
                    difficulty = skill_info['difficulty_level']
                    related_roles = skill_info.get('related_roles', [])[:5]  # Get top 5 related roles

                    response = f"{skill_name.title()} is a {skill_type} skill with {difficulty} difficulty level.\n\n"
                    response += f"Careers related to {skill_name}:\n"
                    for role in related_roles:
                        response += f"- {role}\n"

                    return response
    except FileNotFoundError:
        print("Skills dataset not found")
    except json.JSONDecodeError:
        print("Error reading skills dataset")

    # Check for general career path queries
    if any(word in message for word in ['career path', 'career option', 'career guidance', 'career advice', 'career direction']):
        return "I can help with career guidance! Here are some common career paths:\n\n" + \
               "Technical: Software Engineer → Senior Engineer → Tech Lead → Engineering Manager\n" + \
               "Product: Product Manager → Senior PM → Director of Product → VP of Product\n" + \
               "Data: Data Analyst → Data Scientist → Senior Data Scientist → Data Science Manager\n" + \
               "Management: Individual Contributor → Team Lead → Manager → Senior Manager"

    # Check for salary-related queries
    if any(word in message for word in ['salary', 'package', 'pay', 'compensation', 'income']):
        return "Salary varies by role, experience, location, and company. Generally:\n\n" + \
               "- Entry level (0-2 years): $50K-80K\n" + \
               "- Mid level (3-5 years): $80K-130K\n" + \
               "- Senior level (6+ years): $130K-200K+\n\n" + \
               "Salaries can be higher in tech hubs like SF, NYC, or Seattle. Consider equity compensation too."

    # Check for skill development queries
    if any(word in message for word in ['learn', 'improve', 'develop', 'enhance', 'master', 'study']):
        return "To develop your skills:\n\n" + \
               "1. Take online courses (Coursera, Udemy, edX)\n" + \
               "2. Practice with hands-on projects\n" + \
               "3. Contribute to open-source projects\n" + \
               "4. Join professional communities\n" + \
               "5. Attend workshops and conferences\n" + \
               "6. Find a mentor in your field"

    # Check for interview preparation queries
    if any(word in message for word in ['interview', 'interview prep', 'prepare for interview', 'interview tips']):
        return "For interview preparation:\n\n" + \
               "Technical roles: Practice coding problems, system design, and technical concepts\n" + \
               "Non-technical roles: Prepare STAR method examples, research the company, practice behavioral questions\n\n" + \
               "General tips: Research the company, prepare questions to ask, practice common questions, dress appropriately, and follow up with a thank you note."

    # Check for certification queries
    if any(word in message for word in ['certification', 'certificate', 'certified']):
        return "Popular certifications by field:\n\n" + \
               "Cloud: AWS, Azure, GCP certifications\n" + \
               "Project Management: PMP, Scrum Master\n" + \
               "Data: Google Data Analytics, IBM Data Science\n" + \
               "Security: CISSP, CEH, CompTIA Security+\n" + \
               "DevOps: Docker, Kubernetes, Terraform certifications"

    # If we have context with assessment results, provide more personalized responses
    if context and 'assessmentId' in context:
        # Get assessment data from context
        assessment_id = context.get('assessmentId', '')
        job_role = context.get('jobRole', '')
        skills = context.get('skills', [])
        resume_data = context.get('resumeData', {})

        # Handle specific queries with context
        if 'skill' in message:
            if skills:
                strong_skills = [skill for skill in skills if len(skill) > 0]
                if strong_skills:
                    return f"Based on your assessment, your strongest skills are: {', '.join(strong_skills[:3])}. These skills align well with roles like {job_role or 'specialist positions'}."

            # If resume data is available, use it to answer skill questions
            if resume_data and 'skills' in resume_data:
                resume_skills = resume_data.get('skills', [])
                if resume_skills:
                    return f"Based on your resume, your skills include: {', '.join(resume_skills[:5])}. These skills align well with roles in {job_role or 'your field'}."
            return random.choice(responses['skills'])
        elif any(word in message for word in ['job', 'role', 'career']):
            if job_role:
                return f"Based on your skills and assessment, I recommend considering roles related to {job_role}. Your profile shows a strong match for this career path."
            return random.choice(responses['jobs'])
        elif any(word in message for word in ['improve', 'learn', 'better', 'weak']):
            if skills and len(skills) > 1:
                # Suggest improving the last skill as an example
                skill_to_improve = skills[-1] if skills else "technical skills"
                return f"To improve your {skill_to_improve}, I recommend taking online courses, practicing with hands-on projects, and joining professional communities."

            # If resume data is available, use it to suggest improvements
            if resume_data and 'skills' in resume_data:
                resume_skills = resume_data.get('skills', [])
                if resume_skills:
                    return f"Based on your resume skills ({', '.join(resume_skills[:3])}), I recommend focusing on {resume_skills[-1] if resume_skills else 'technical skills'} to enhance your profile."
            return random.choice(responses['improvement'])
        elif any(word in message for word in ['result', 'score', 'performance']):
            return f"I can see you've completed an assessment for the role of {job_role or 'a professional position'}. Your skills in {', '.join(skills[:2])} show strong potential. Would you like specific advice on any of these areas?"
        elif 'resume' in message or 'profile' in message:
            if resume_data:
                skills_str = ', '.join(resume_data.get('skills', [])[:3])
                experience = resume_data.get('experience_years', 0)
                job_matches = resume_data.get('job_matches', [])

                response = f"Based on your resume:\n"
                response += f"- Skills: {skills_str or 'No skills detected'}\n"
                response += f"- Experience: {experience} years\n"
                if job_matches:
                    top_match = job_matches[0] if job_matches else {}
                    response += f"- Best match: {top_match.get('role', 'No matches found')}\n"
                response += f"\nYou can ask me specific questions about job roles based on your resume!"

                return response
            else:
                return "I don't have your resume data yet. Please upload your resume to get personalized insights."
        elif any(word in message for word in ['match', 'job match', 'suitable']):
            if resume_data and 'job_matches' in resume_data:
                job_matches = resume_data.get('job_matches', [])
                if job_matches:
                    response = "Based on your resume, here are the best job matches:\n"
                    for match in job_matches[:3]:  # Show top 3 matches
                        response += f"- {match.get('role', 'N/A')} ({match.get('match_percentage', 0)}% match)\n"
                        if match.get('missing_skills'):
                            response += f"  Missing skills: {', '.join(match.get('missing_skills')[:3])}\n"
                    return response
            return random.choice(responses['jobs'])

    # Handle specific queries about assessment structure
    if any(word in message for word in ['assessment', 'structure', 'format']):
        return "Our assessment follows this structure:\n\n**Easy Level**: 25-30 multiple choice questions (MCQ)\n**Medium Level**: 25-30 MCQ + open-ended questions\n**Advanced Level**: 25-30 open-ended questions\n\nFor technical assessments: 4-5 coding questions per level (all open-ended)\nFor non-technical assessments: 4-5 soft skills questions per level (all open-ended)"

    if any(word in message for word in ['technical', 'coding']):
        return "Technical assessments include:\n- Easy Level: 25-30 MCQ questions\n- Medium Level: 25-30 MCQ + open-ended questions\n- Advanced Level: 25-30 open-ended questions\nPlus 4-5 coding challenges per level (all open-ended)"

    if any(word in message for word in ['non technical', 'soft skill', 'softskill']):
        return "Non-technical assessments include:\n- Easy Level: 25-30 MCQ questions\n- Medium Level: 25-30 MCQ + open-ended questions\n- Advanced Level: 25-30 open-ended questions\nPlus 4-5 soft skills scenarios per level (all open-ended)"

    if 'datascience' in message or 'data science' in message:
        return "For Data Science roles, our assessment covers:\n- Technical skills: Python, R, SQL, Machine Learning, Statistics\n- Non-technical skills: Communication, Problem Solving, Business Acumen\n\nEach level has 25-30 general questions plus 4-5 specialized questions per category."

    if 'java' in message:
        return "For Java roles, our assessment covers:\n- Technical skills: Core Java, Spring Framework, Database concepts, OOP\n- Non-technical skills: Team Collaboration, Problem Solving, Communication\n\nEach level has 25-30 general questions plus 4-5 coding challenges per level."

    if any(word in message for word in ['match', 'job match', 'suitable']):
        return "To find suitable jobs for your skills, I recommend completing an assessment first. Based on your performance, we'll match you with roles like:\n- Software Engineer (for technical skills)\n- Data Analyst (for data skills)\n- Project Manager (for leadership skills)\n- Business Analyst (for analytical skills)"

    # Default responses for general queries
    if any(word in message for word in ['hello', 'hi', 'hey']):
        return random.choice(responses['greeting'])
    elif 'skill' in message:
        return random.choice(responses['skills'])
    elif any(word in message for word in ['job', 'role', 'career']):
        return random.choice(responses['jobs'])
    elif any(word in message for word in ['improve', 'learn', 'better']):
        return random.choice(responses['improvement'])
    else:
        return random.choice(responses['default'])

def analyze_skills_in_real_time(assessment_id):
    """Analyze skills in real-time based on current assessment progress"""
    # In a real implementation, this would connect to the questions API
    # to get current assessment data

    # For demonstration, we'll return mock data
    return {
        "strong_skills": ["Communication", "Problem Solving", "Leadership"],
        "improvement_areas": ["Technical Skills", "Data Analysis", "Project Management"],
        "progress": 75,
        "estimated_completion": "2 days"
    }


def get_skill_gap_analysis(user_id):
    """Get skill gap analysis for the user based on their assessment results"""
    # In a real implementation, this would connect to the database
    # to get user's assessment results and compare with job requirements

    # For demonstration, we'll return mock data
    return {
        "user_id": user_id,
        "overall_analysis": {
            "total_skills_assessed": 15,
            "strong_skills": 8,
            "skills_needing_improvement": 5,
            "weak_skills": 2
        },
        "detailed_gaps": [
            {
                "job_role": "Software Engineer",
                "missing_skills": ["React", "Node.js", "System Design"],
                "what_to_improve": ["Learn React fundamentals", "Practice Node.js development", "Study system design concepts"]
            },
            {
                "job_role": "Data Analyst",
                "missing_skills": ["SQL", "Data Visualization", "Statistics"],
                "what_to_improve": ["Practice SQL queries", "Learn data visualization tools", "Strengthen statistics knowledge"]
            },
            {
                "job_role": "Project Manager",
                "missing_skills": ["Agile Methodology", "Risk Management", "Stakeholder Management"],
                "what_to_improve": ["Get Agile certification", "Study risk management frameworks", "Learn stakeholder engagement techniques"]
            }
        ],
        "recommended_learning_paths": [
            {
                "skill": "React",
                "resources": ["React official documentation", "React courses on Coursera", "React projects on GitHub"],
                "time_estimate": "4-6 weeks"
            },
            {
                "skill": "SQL",
                "resources": ["SQLZoo.net", "W3Schools SQL tutorial", "SQL practice on HackerRank"],
                "time_estimate": "2-3 weeks"
            }
        ]
    }

@bp.route('/message', methods=['POST'])
def chatbot_message():
    """Handle chatbot messages"""
    data = request.get_json()
    user_message = data.get('message', '')
    assessment_id = data.get('assessmentId', '')

    if not user_message:
        return jsonify({'error': 'Message is required'}), 400

    # Create context for the chatbot
    context = {
        'assessmentId': assessment_id,
        'jobRole': data.get('jobRole', ''),
        'skills': data.get('skills', [])
    }

    bot_response = get_chatbot_response(user_message, context)

    return jsonify({
        'userMessage': user_message,
        'botResponse': bot_response,
        'assessmentId': assessment_id
    })

@bp.route('/interact', methods=['POST'])
def chatbot_interact():
    """Handle advanced chatbot interactions with real-time analysis"""
    data = request.get_json()
    user_message = data.get('message', '')
    user_id = data.get('userId', 'anonymous')
    context = data.get('context', {})

    if not user_message:
        return jsonify({'error': 'Message is required'}), 400

    # Handle specific skill gap analysis request
    if 'skill gap' in user_message.lower() or 'gap analysis' in user_message.lower() or 'analyze gaps' in user_message.lower():
        skill_gap_data = get_skill_gap_analysis(user_id)

        response = f"## Skill Gap Analysis for User: {user_id}\n\n"
        response += f"**Overall Assessment**:\n"
        response += f"- Total Skills Assessed: {skill_gap_data['overall_analysis']['total_skills_assessed']}\n"
        response += f"- Strong Skills: {skill_gap_data['overall_analysis']['strong_skills']}\n"
        response += f"- Skills Needing Improvement: {skill_gap_data['overall_analysis']['skills_needing_improvement']}\n"
        response += f"- Weak Skills: {skill_gap_data['overall_analysis']['weak_skills']}\n\n"
        response += f"**Detailed Skill Gaps**:\n"
        for gap in skill_gap_data['detailed_gaps']:
            response += f"\n**{gap['job_role']}**:\n"
            response += f"  - Missing Skills: {', '.join(gap['missing_skills'])}\n"
            response += f"  - What to Improve: {', '.join(gap['what_to_improve'])}\n"

        response += f"\n**Recommended Learning Paths**:\n"
        for path in skill_gap_data['recommended_learning_paths']:
            response += f"\n**{path['skill']}**:\n"
            response += f"  - Resources: {', '.join(path['resources'])}\n"
            response += f"  - Time Estimate: {path['time_estimate']}\n"

        response += f"\nWould you like specific guidance on any of these skills or job roles?"

        return jsonify({'response': response})

    # If we have resume data in context, provide resume-based insights
    resume_data = context.get('resumeData', {})
    if 'resume' in user_message.lower() or 'profile' in user_message.lower() or 'skills' in user_message.lower():
        if resume_data:
            skills_str = ', '.join(resume_data.get('skills', [])[:5])
            experience = resume_data.get('experience_years', 0)
            suggested_track = resume_data.get('suggested_track', 'Not determined')
            job_matches = resume_data.get('job_matches', [])[:3]

            response = f"Based on your resume:\n\n"
            response += f"**Skills Identified**: {skills_str or 'No skills detected'}\n"
            response += f"**Years of Experience**: {experience}\n"
            response += f"**Suggested Assessment Track**: {suggested_track}\n\n"

            if job_matches:
                response += f"**Recommended Job Matches**:\n"
                for i, match in enumerate(job_matches, 1):
                    response += f"{i}. {match.get('role', 'N/A')} ({match.get('match_percentage', 0)}% match)\n"
                    if match.get('missing_skills'):
                        response += f"   Missing: {', '.join(match['missing_skills'][:3])}\n"

            return jsonify({'response': response})

    # If we have an assessment ID, get real-time analysis
    assessment_id = context.get('assessmentId', '')
    if assessment_id:
        # Get real-time skill analysis
        skill_analysis = analyze_skills_in_real_time(assessment_id)

        # Enhance response with real-time data
        if 'skill' in user_message.lower() or 'improve' in user_message.lower():
            response = f"Based on your real-time assessment progress:\n\n"
            response += f"**Strong Skills**: {', '.join(skill_analysis['strong_skills'])}\n"
            response += f"**Areas for Improvement**: {', '.join(skill_analysis['improvement_areas'])}\n"
            response += f"**Progress**: {skill_analysis['progress']}% complete\n\n"
            response += "Focus on strengthening your technical skills and data analysis capabilities for better results."
            return jsonify({'response': response})
        elif 'job' in user_message.lower() or 'career' in user_message.lower():
            job_role = context.get('jobRole', 'Professional')
            response = f"Based on your current assessment as a {job_role}:\n\n"
            response += f"Your skills in {', '.join(skill_analysis['strong_skills'][:2])} show strong potential.\n"
            response += f"With your current progress, you could be ready for entry-level positions in {job_role} roles in approximately {skill_analysis['estimated_completion']}.\n\n"
            response += "To accelerate your career path, focus on the improvement areas we've identified."
            return jsonify({'response': response})

    # Default response using context
    bot_response = get_chatbot_response(user_message, context)

    return jsonify({'response': bot_response})


@bp.route('/skill-gap-analysis', methods=['POST'])
def get_skill_gap_analysis_route():
    """Get skill gap analysis for a user"""
    data = request.get_json()
    user_id = data.get('userId', 'anonymous')

    skill_gap_data = get_skill_gap_analysis(user_id)

    return jsonify(skill_gap_data)