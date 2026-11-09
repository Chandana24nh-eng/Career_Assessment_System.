#!/usr/bin/env python3
"""
Test script for AI Career Coach Bot
Verifies that all components work together correctly
"""
import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

import json
from career_coach_bot.career_coach_bot import CareerCoachBot

def test_career_coach():
    """Test the career coach bot with a sample resume"""
    print("Testing AI Career Coach Bot...")

    # Initialize the career coach
    coach = CareerCoachBot()

    # Sample resume text
    sample_resume = """
    Jane Smith
    Senior Software Engineer

    CONTACT
    Email: jane.smith@email.com
    Phone: (555) 123-4567
    Location: San Francisco, CA

    SUMMARY
    Experienced full-stack developer with 5 years of experience building scalable web applications.
    Proficient in Python, JavaScript, React, and cloud technologies.

    SKILLS
    • Programming: Python, JavaScript, Java, Go
    • Web Technologies: React, Node.js, HTML, CSS, REST APIs
    • Databases: PostgreSQL, MongoDB, Redis
    • Cloud & DevOps: AWS, Docker, Kubernetes, Terraform
    • Data Science: Pandas, NumPy, Scikit-learn
    • Soft Skills: Leadership, Communication, Problem Solving

    EXPERIENCE
    Senior Software Engineer | Tech Corp | Jan 2021 - Present
    - Led development of microservices architecture using Python and Docker
    - Implemented CI/CD pipelines with Jenkins and Kubernetes
    - Managed cloud infrastructure on AWS, reducing costs by 30%
    - Mentored junior developers and conducted code reviews

    Software Developer | StartupXYZ | Jun 2019 - Dec 2020
    - Developed frontend applications using React and Redux
    - Built REST APIs with Node.js and Express
    - Collaborated with UX designers to implement responsive interfaces
    - Participated in Agile ceremonies and sprint planning

    EDUCATION
    Master of Science in Computer Science
    University of California, Berkeley | 2017 - 2019

    Bachelor of Science in Software Engineering
    San Jose State University | 2013 - 2017

    PROJECTS
    E-commerce Platform
    - Built a full-stack e-commerce solution using React, Node.js, and PostgreSQL
    - Implemented payment processing with Stripe API
    - Deployed on AWS with Docker containers and ECS

    Machine Learning Pipeline
    - Developed a data pipeline for processing and analyzing user behavior
    - Used Pandas and Scikit-learn for feature engineering and model training
    - Created dashboards with Plotly for data visualization
    """

    print("Processing sample resume...")

    # Process the resume
    results = coach.process_resume(sample_resume, input_type="text")

    # Display results
    if "error" in results:
        print(f"Error: {results['error']}")
        return False

    print("\n" + "="*60)
    print("AI CAREER COACH RESULTS")
    print("="*60)

    # Resume Analysis
    print("\n📋 RESUME ANALYSIS")
    print(f"Sections found: {', '.join(results['resume_analysis']['sections'])}")

    print("\n🔧 SKILLS EXTRACTED:")
    for category, skills in results['resume_analysis']['skills'].items():
        print(f"  {category}: {', '.join(skills) if isinstance(skills, list) else skills}")

    # Predicted Roles
    print("\n🎯 PREDICTED JOB ROLES:")
    for i, role_info in enumerate(results['predicted_roles'], 1):
        print(f"  {i}. {role_info['role']} (Confidence: {role_info['confidence']:.2f})")

    # Top Role Details
    top_role = results['predicted_roles'][0]['role'] if results['predicted_roles'] else "Unknown"
    print(f"\n🏆 TOP RECOMMENDED ROLE: {top_role}")
    print(f"   Description: {results['top_role_details']['description']}")
    print(f"   Salary Range: {results['top_role_details']['salary_range']}")
    print(f"   Growth Rate: {results['top_role_details']['growth_rate']}")

    # Skill Gap Analysis
    print("\n🔍 SKILL GAP ANALYSIS:")
    gap_analysis = results['skill_gap_analysis']
    print(f"   Target Role: {gap_analysis['target_role']}")
    print(f"   Proficiency Score: {gap_analysis['proficiency_score']}%")
    print(f"   Required Skills: {', '.join(gap_analysis['required_skills'])}")
    print(f"   Missing Skills: {', '.join(gap_analysis['missing_skills']) if gap_analysis['missing_skills'] else 'None'}")

    if gap_analysis['improvement_recommendations']:
        print("\n   💡 IMPROVEMENT RECOMMENDATIONS:")
        for i, rec in enumerate(gap_analysis['improvement_recommendations'], 1):
            print(f"     {i}. {rec}")

    # Job Opportunities
    print("\n💼 JOB OPPORTUNITIES:")
    for i, job_match in enumerate(results['job_opportunities'], 1):
        job = job_match['job']
        print(f"  {i}. {job['title']} at {job['company']}")
        print(f"     Location: {job['location']}")
        print(f"     Match Score: {job_match['match_score']:.1f}%")
        print(f"     Description: {job['description'][:80]}...")
        print()

    print("="*60)
    print("✅ Career Coach Bot test completed successfully!")
    print("="*60)

    return True

def main():
    """Main test function"""
    print("=== AI Career Coach Bot Test ===\n")

    try:
        success = test_career_coach()
        if success:
            print("\n🎉 All tests passed! The Career Coach Bot is ready for use.")
        else:
            print("\n❌ Some tests failed. Please check the output above.")
    except Exception as e:
        print(f"\n💥 Test failed with error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()