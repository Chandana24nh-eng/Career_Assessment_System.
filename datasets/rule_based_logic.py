"""
Rule-based logic for question selection based on missing skills and difficulty
This is deterministic logic, not ML, as specified in requirements
"""

import json
import random
from typing import List, Dict, Any


def calculate_skill_gap(user_skills: List[str], job_role_skills: List[str]) -> List[str]:
    """
    Calculate which skills the user is missing compared to job role requirements
    """
    return [skill for skill in job_role_skills if skill not in user_skills]


def select_questions_by_skill_gap(
    all_questions: List[Dict[str, Any]],
    skill_gaps: List[str],
    difficulty_distribution: Dict[str, int]
) -> List[Dict[str, Any]]:
    """
    Select questions based on skill gaps and desired difficulty distribution
    """
    selected_questions = []

    for skill in skill_gaps:
        # Get questions for this skill
        skill_questions = [q for q in all_questions if q['skill_tag'] == skill]

        # Distribute by difficulty according to requirements
        for difficulty, count in difficulty_distribution.items():
            difficulty_questions = [q for q in skill_questions if q['difficulty'] == difficulty]
            selected = random.sample(difficulty_questions, min(count, len(difficulty_questions)))
            selected_questions.extend(selected)

    return selected_questions


def get_difficulty_distribution(experience_level: str) -> Dict[str, int]:
    """
    Get difficulty distribution based on user's experience level
    """
    distributions = {
        "fresher": {"easy": 3, "medium": 2, "hard": 1},
        "junior": {"easy": 2, "medium": 3, "hard": 1},
        "senior": {"easy": 1, "medium": 2, "hard": 3}
    }

    return distributions.get(experience_level, distributions["junior"])


def calculate_skill_match_percentage(user_skills: List[str], job_role_skills: List[str]) -> float:
    """
    Calculate the percentage of required skills that the user has
    """
    if not job_role_skills:
        return 0.0

    matched_skills = [skill for skill in user_skills if skill in job_role_skills]
    return round(len(matched_skills) / len(job_role_skills) * 100, 2)


def recommend_questions_for_user(
    user_profile: Dict[str, Any],
    job_role: Dict[str, Any],
    all_questions: List[Dict[str, Any]]
) -> Dict[str, Any]:
    """
    Main function to recommend questions for a user based on their profile and target job role
    """
    # Calculate skill gaps
    skill_gaps = calculate_skill_gap(user_profile['skills'], job_role['required_skills'])

    # Get appropriate difficulty distribution
    difficulty_dist = get_difficulty_distribution(job_role['experience_level'])

    # Select questions based on skill gaps
    recommended_questions = select_questions_by_skill_gap(
        all_questions,
        skill_gaps,
        difficulty_dist
    )

    # Calculate skill match percentage
    skill_match = calculate_skill_match_percentage(
        user_profile['skills'],
        job_role['required_skills']
    )

    return {
        "recommended_questions": recommended_questions,
        "skill_gaps": skill_gaps,
        "skill_match_percentage": skill_match,
        "target_job_role": job_role['job_role_name']
    }


# Example usage
if __name__ == "__main__":
    # Load sample data
    with open("datasets/job_roles.json", "r") as f:
        job_roles = json.load(f)

    with open("datasets/skills.json", "r") as f:
        skills = json.load(f)

    # Combine technical and non-technical questions
    import os
    all_questions = []

    # Load technical questions
    if os.path.exists("datasets/technical/questions/technical_questions.json"):
        with open("datasets/technical/questions/technical_questions.json", "r") as f:
            all_questions.extend(json.load(f))

    # Load non-technical questions
    if os.path.exists("datasets/non_technical/questions/non_technical_questions.json"):
        with open("datasets/non_technical/questions/non_technical_questions.json", "r") as f:
            all_questions.extend(json.load(f))

    # Example user profile
    user_profile = {
        "user_id": "U001",
        "name": "John Doe",
        "skills": ["python", "javascript", "sql", "leadership"],  # Some skills but not all
        "experience_level": "junior"
    }

    # Example job role (using the first one from the dataset)
    target_job_role = job_roles[0]  # Software Engineer

    # Get recommendations
    recommendations = recommend_questions_for_user(
        user_profile,
        target_job_role,
        all_questions
    )

    print(f"Skill Match: {recommendations['skill_match_percentage']}%")
    print(f"Skill Gaps: {recommendations['skill_gaps']}")
    print(f"Recommended Questions Count: {len(recommendations['recommended_questions'])}")
    print("\nSample Recommended Questions:")
    for i, q in enumerate(recommendations['recommended_questions'][:3]):  # Show first 3
        print(f"  {i+1}. {q['question_text'][:60]}... (Skill: {q['skill_tag']}, Difficulty: {q['difficulty']})")