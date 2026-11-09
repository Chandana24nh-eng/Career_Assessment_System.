#!/usr/bin/env python3
"""
Component test for AI Career Coach Bot
Tests individual components without circular imports
"""
import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

def test_resume_parser():
    """Test the resume parser component"""
    print("Testing Resume Parser...")

    from career_coach_bot.resume_parser import ResumeParser

    parser = ResumeParser()

    # Sample resume text
    sample_resume = """
    John Doe
    Software Engineer

    Skills:
    Python, JavaScript, React, Node.js, SQL, Docker, AWS

    Experience:
    Senior Software Engineer at Tech Corp (2020-Present)
    - Developed web applications using React and Node.js
    - Implemented CI/CD pipelines with Docker and Jenkins
    - Managed cloud infrastructure on AWS

    Education:
    Bachelor of Science in Computer Science
    University of Technology (2016-2020)

    Projects:
    E-commerce Platform
    - Built a full-stack e-commerce solution using React and Node.js
    - Integrated payment processing and inventory management
    """

    # Parse the resume
    parsed_resume = parser.parse_resume_text(sample_resume)

    print("Resume parsed successfully!")
    print(f"Skills found: {list(parsed_resume['skills'].keys())}")
    print(f"Experience entries: {len(parsed_resume['experience'])}")
    print(f"Education entries: {len(parsed_resume['education'])}")
    print(f"Projects found: {len(parsed_resume['projects'])}")
    print()
    return True

def test_skill_gap_analyzer():
    """Test the skill gap analyzer component"""
    print("Testing Skill Gap Analyzer...")

    from career_coach_bot.skill_gap_analyzer import SkillGapAnalyzer

    analyzer = SkillGapAnalyzer()

    # Sample resume skills
    sample_skills = {
        "Programming Languages": ["Python", "JavaScript"],
        "Web Technologies": ["React", "HTML", "CSS"],
        "Databases": ["SQL"]
    }

    # Analyze gaps for Full Stack Developer role
    gap_analysis = analyzer.analyze_skill_gaps(sample_skills, "Full Stack Developer")

    print("Skill gap analysis completed!")
    print(f"Target role: {gap_analysis['target_role']}")
    print(f"Proficiency score: {gap_analysis['proficiency_score']}%")
    print(f"Missing skills: {gap_analysis['missing_skills']}")
    print(f"Recommendations: {len(gap_analysis['improvement_recommendations'])}")
    print()
    return True

def main():
    """Main test function"""
    print("=== AI Career Coach Bot Component Tests ===\n")

    try:
        success1 = test_resume_parser()
        success2 = test_skill_gap_analyzer()

        if success1 and success2:
            print("✅ All component tests passed!")
        else:
            print("❌ Some tests failed.")
    except Exception as e:
        print(f"❌ Test failed with error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()