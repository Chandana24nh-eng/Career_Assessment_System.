#!/usr/bin/env python3
"""
Script to expand job roles dataset to 300+ roles
"""

import json
import os
from collections import defaultdict

def expand_technical_roles():
    """Expand technical job roles"""
    technical_roles = {
        "Software Development": [
            "Software Engineer", "Frontend Developer", "Backend Developer",
            "Full Stack Developer", "Mobile Developer", "DevOps Engineer",
            "Software Architect", "QA Engineer", "Automation Engineer",
            "Release Engineer", "Site Reliability Engineer", "Platform Engineer",
            "Embedded Systems Engineer", "Game Developer", "VR/AR Developer"
        ],
        "Data & Analytics": [
            "Data Scientist", "Data Engineer", "Data Analyst",
            "Machine Learning Engineer", "AI Research Scientist", "Business Intelligence Analyst",
            "Data Architect", "Big Data Engineer", "Quantitative Analyst",
            "Research Scientist", "NLP Engineer", "Computer Vision Engineer"
        ],
        "Cybersecurity": [
            "Security Engineer", "Information Security Analyst", "Security Architect",
            "Penetration Tester", "Security Consultant", "Incident Responder",
            "Forensic Analyst", "Threat Analyst", "Security Operations Center (SOC) Analyst",
            "Chief Information Security Officer (CISO)", "Cryptographer"
        ],
        "Cloud & Infrastructure": [
            "Cloud Architect", "Cloud Engineer", "Solutions Architect",
            "System Administrator", "Network Engineer", "Database Administrator",
            "Storage Engineer", "Infrastructure Engineer", "Platform Engineer",
            "Site Reliability Engineer", "Cloud Security Engineer"
        ],
        "Product & Design": [
            "Product Manager", "Technical Product Manager", "UX Designer",
            "UI Designer", "Product Designer", "Interaction Designer",
            "User Researcher", "Information Architect", "Visual Designer"
        ]
    }

    # Expand each category
    expanded_roles = {}
    for category, roles in technical_roles.items():
        expanded_roles[category] = []
        for role in roles:
            expanded_roles[category].append(role)
            # Add variations
            if "Engineer" in role:
                expanded_roles[category].append(f"Senior {role}")
                expanded_roles[category].append(f"Lead {role}")
                expanded_roles[category].append(f"Principal {role}")
            elif "Developer" in role:
                expanded_roles[category].append(f"Senior {role}")
                expanded_roles[category].append(f"Lead {role}")
                expanded_roles[category].append(f"Principal {role}")
            elif "Analyst" in role:
                expanded_roles[category].append(f"Senior {role}")
                expanded_roles[category].append(f"Lead {role}")

    return expanded_roles

def expand_non_technical_roles():
    """Expand non-technical job roles"""
    non_technical_roles = {
        "Business & Management": [
            "Business Manager", "Operations Manager", "Project Manager",
            "Program Manager", "Scrum Master", "Product Owner",
            "Business Analyst", "Management Consultant", "Strategy Consultant",
            "Business Development Manager", "Account Manager", "Client Success Manager"
        ],
        "Marketing & Communications": [
            "Marketing Manager", "Digital Marketing Manager", "Content Marketing Manager",
            "Social Media Manager", "Brand Manager", "Marketing Analyst",
            "Public Relations Manager", "Communications Specialist", "Copywriter",
            "Creative Director", "Marketing Coordinator", "Growth Marketing Manager"
        ],
        "Sales": [
            "Sales Representative", "Account Executive", "Sales Manager",
            "Sales Director", "Business Development Representative", "Customer Success Manager",
            "Sales Operations Manager", "Key Account Manager", "Sales Consultant"
        ],
        "Human Resources": [
            "HR Manager", "Recruiter", "Talent Acquisition Specialist",
            "HR Business Partner", "Learning & Development Specialist", "Compensation Analyst",
            "HR Generalist", "Employee Relations Specialist", "HRIS Manager"
        ],
        "Finance & Accounting": [
            "Financial Analyst", "Accountant", "Finance Manager",
            "Controller", "Financial Planning & Analysis Analyst", "Treasury Analyst",
            "Tax Specialist", "Audit Manager", "Risk Analyst"
        ]
    }

    # Expand each category
    expanded_roles = {}
    for category, roles in non_technical_roles.items():
        expanded_roles[category] = []
        for role in roles:
            expanded_roles[category].append(role)
            # Add senior variations
            expanded_roles[category].append(f"Senior {role}")
            expanded_roles[category].append(f"Lead {role}")
            if "Manager" in role:
                expanded_roles[category].append(f"Director of {role.replace('Manager', '')}")

    return expanded_roles

def create_skill_mappings(technical_roles, non_technical_roles):
    """Create skill mappings for job roles"""
    skill_mappings = {}

    # Technical skill mappings
    technical_skills = {
        "Software Engineer": ["Python", "Java", "JavaScript", "C++", "Git", "Docker", "Kubernetes", "RESTful APIs", "Database Design"],
        "Frontend Developer": ["HTML", "CSS", "JavaScript", "React", "Vue.js", "Angular", "Responsive Design", "Webpack", "TypeScript"],
        "Backend Developer": ["Node.js", "Python", "Java", "SQL", "MongoDB", "PostgreSQL", "API Development", "Microservices", "Redis"],
        "Data Scientist": ["Python", "R", "SQL", "Machine Learning", "Statistics", "Pandas", "NumPy", "Scikit-learn", "TensorFlow"],
        "DevOps Engineer": ["Linux", "Docker", "Kubernetes", "CI/CD", "AWS", "Azure", "Terraform", "Jenkins", "Ansible"],
        "Security Engineer": ["Cybersecurity", "Network Security", "Encryption", "Penetration Testing", "Incident Response", "Compliance"],
        "Cloud Architect": ["AWS", "Azure", "GCP", "Cloud Security", "Microservices", "Serverless", "Infrastructure as Code", "Networking"],
        "Product Manager": ["Product Strategy", "Market Research", "Agile Methodology", "User Experience", "Data Analysis", "Stakeholder Management"],
        "UX Designer": ["User Research", "Wireframing", "Prototyping", "Usability Testing", "Information Architecture", "Interaction Design"]
    }

    # Non-technical skill mappings
    non_technical_skills = {
        "Business Manager": ["Strategic Planning", "Financial Management", "Team Leadership", "Project Management", "Business Analysis"],
        "Marketing Manager": ["Digital Marketing", "Content Strategy", "SEO/SEM", "Social Media Marketing", "Analytics", "Brand Management"],
        "Sales Representative": ["Lead Generation", "Customer Relationship Management", "Negotiation", "Sales Process", "Communication"],
        "HR Manager": ["Recruitment", "Employee Relations", "Performance Management", "Training & Development", "Labor Laws"],
        "Financial Analyst": ["Financial Modeling", "Data Analysis", "Investment Analysis", "Risk Assessment", "Financial Reporting"]
    }

    # Add mappings for all roles
    for category_roles in technical_roles.values():
        for role in category_roles:
            base_role = role.replace("Senior ", "").replace("Lead ", "").replace("Principal ", "")
            if base_role in technical_skills:
                skill_mappings[role] = technical_skills[base_role]
            else:
                # Default skills for technical roles
                skill_mappings[role] = ["Problem Solving", "Analytical Thinking", "Communication", "Project Management"]

    for category_roles in non_technical_roles.values():
        for role in category_roles:
            base_role = role.replace("Senior ", "").replace("Lead ", "").replace("Director of ", "")
            if base_role in non_technical_skills:
                skill_mappings[role] = non_technical_skills[base_role]
            else:
                # Default skills for non-technical roles
                skill_mappings[role] = ["Communication", "Leadership", "Problem Solving", "Project Management"]

    return skill_mappings

def generate_job_roles_json():
    """Generate the complete job roles JSON file"""
    # Expand roles
    technical_roles = expand_technical_roles()
    non_technical_roles = expand_non_technical_roles()

    # Create skill mappings
    skill_mappings = create_skill_mappings(technical_roles, non_technical_roles)

    # Flatten roles lists
    all_technical_roles = []
    all_non_technical_roles = []

    for category_roles in technical_roles.values():
        all_technical_roles.extend(category_roles)

    for category_roles in non_technical_roles.values():
        all_non_technical_roles.extend(category_roles)

    # Create the JSON structure
    job_roles_data = {
        "metadata": {
            "total_roles": len(all_technical_roles) + len(all_non_technical_roles),
            "technical_roles_count": len(all_technical_roles),
            "non_technical_roles_count": len(all_non_technical_roles),
            "last_updated": "2025-01-01"
        },
        "categories": {
            "Technical": {
                "description": "Technology-focused roles requiring technical skills",
                "subcategories": list(technical_roles.keys()),
                "roles": all_technical_roles,
                "skill_mappings": {role: skills for role, skills in skill_mappings.items() if role in all_technical_roles}
            },
            "Non-Technical": {
                "description": "Business and management roles focusing on soft skills",
                "subcategories": list(non_technical_roles.keys()),
                "roles": all_non_technical_roles,
                "skill_mappings": {role: skills for role, skills in skill_mappings.items() if role in all_non_technical_roles}
            }
        }
    }

    return job_roles_data

def save_job_roles_data(data, output_dir):
    """Save job roles data to JSON files"""
    # Ensure output directory exists
    os.makedirs(output_dir, exist_ok=True)

    # Save main job roles file
    main_file = os.path.join(output_dir, "job_roles_expanded.json")
    with open(main_file, 'w') as f:
        json.dump(data, f, indent=2)

    # Save separate files for technical and non-technical roles
    technical_file = os.path.join(output_dir, "technical.json")
    technical_data = {
        "roles": data["categories"]["Technical"]["roles"],
        "skillsMapping": data["categories"]["Technical"]["skill_mappings"]
    }
    with open(technical_file, 'w') as f:
        json.dump(technical_data, f, indent=2)

    non_technical_file = os.path.join(output_dir, "non_technical.json")
    non_technical_data = {
        "roles": data["categories"]["Non-Technical"]["roles"],
        "skillsMapping": data["categories"]["Non-Technical"]["skill_mappings"]
    }
    with open(non_technical_file, 'w') as f:
        json.dump(non_technical_data, f, indent=2)

    print(f"Generated {len(data['categories']['Technical']['roles'])} technical roles")
    print(f"Generated {len(data['categories']['Non-Technical']['roles'])} non-technical roles")
    print(f"Total roles: {data['metadata']['total_roles']}")
    print(f"Files saved to {output_dir}")

def main():
    """Main function to generate expanded job roles dataset"""
    print("Expanding job roles dataset...")

    # Generate the data
    job_roles_data = generate_job_roles_json()

    # Save to data directory
    output_dir = os.path.join(os.path.dirname(__file__), "..", "data", "job_roles")
    save_job_roles_data(job_roles_data, output_dir)

    print("Job roles expansion completed successfully!")

if __name__ == "__main__":
    main()