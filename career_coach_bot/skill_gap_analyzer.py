#!/usr/bin/env python3
"""
Skill Gap Analyzer for AI Career Coach Bot
Identifies missing skills between a user's resume and target job roles
"""
import json
from pathlib import Path

class SkillGapAnalyzer:
    def __init__(self, job_roles_data=None):
        """Initialize the skill gap analyzer"""
        self.job_roles_data = job_roles_data or []
        if not self.job_roles_data:
            self._load_job_roles_data()

    def _load_job_roles_data(self):
        """Load job roles data from the datasets"""
        try:
            dataset_path = Path("../datasets/job_roles.json")
            if dataset_path.exists():
                with open(dataset_path, 'r') as f:
                    self.job_roles_data = json.load(f)
            else:
                # Fallback data
                self.job_roles_data = [
                    {
                        "id": "T001",
                        "role": "Full Stack Developer",
                        "category": "Technical",
                        "skills": ["HTML", "CSS", "JavaScript", "React", "Node.js", "Database"],
                        "difficulty_distribution": {"easy": 10, "medium": 10, "advanced": 10}
                    },
                    {
                        "id": "T002",
                        "role": "Data Scientist",
                        "category": "Technical",
                        "skills": ["Python", "Statistics", "Machine Learning", "Data Visualization", "SQL"],
                        "difficulty_distribution": {"easy": 8, "medium": 12, "advanced": 10}
                    }
                ]
        except Exception as e:
            print(f"Error loading job roles data: {e}")
            self.job_roles_data = []

    def flatten_resume_skills(self, resume_skills):
        """
        Flatten resume skills from categorized format to a simple list

        Args:
            resume_skills (dict): Skills categorized by type

        Returns:
            list: Flattened list of skills
        """
        flattened_skills = []
        for category_skills in resume_skills.values():
            if isinstance(category_skills, list):
                flattened_skills.extend([skill.lower() for skill in category_skills])
            else:
                flattened_skills.append(category_skills.lower())
        return flattened_skills

    def analyze_skill_gaps(self, resume_skills, target_role_name):
        """
        Analyze skill gaps between resume and target job role

        Args:
            resume_skills (dict): Skills extracted from resume
            target_role_name (str): Target job role to analyze against

        Returns:
            dict: Skill gap analysis results
        """
        # Flatten resume skills
        resume_skill_list = self.flatten_resume_skills(resume_skills)

        # Find the target role in job roles data
        target_role = None
        for role in self.job_roles_data:
            if role.get("role", "").lower() == target_role_name.lower():
                target_role = role
                break

        if not target_role:
            return {
                "error": f"Target role '{target_role_name}' not found in job roles database",
                "required_skills": [],
                "current_skills": resume_skill_list,
                "missing_skills": [],
                "proficiency_score": 0
            }

        # Get required skills for the target role
        required_skills = [skill.lower() for skill in target_role.get("skills", [])]

        # Identify missing skills
        missing_skills = []
        matched_skills = []

        for skill in required_skills:
            # Check if skill is in resume (with some flexibility for partial matches)
            skill_matched = False
            for resume_skill in resume_skill_list:
                if self._skills_match(skill, resume_skill):
                    matched_skills.append(skill)
                    skill_matched = True
                    break

            if not skill_matched:
                missing_skills.append(skill)

        # Calculate proficiency score
        total_required = len(required_skills)
        matched_count = len(matched_skills)
        proficiency_score = (matched_count / total_required) * 100 if total_required > 0 else 0

        return {
            "target_role": target_role_name,
            "required_skills": required_skills,
            "current_skills": resume_skill_list,
            "matched_skills": matched_skills,
            "missing_skills": missing_skills,
            "proficiency_score": round(proficiency_score, 2),
            "improvement_recommendations": self._generate_recommendations(missing_skills)
        }

    def _skills_match(self, required_skill, resume_skill):
        """
        Check if two skills match (with some flexibility)

        Args:
            required_skill (str): Required skill from job role
            resume_skill (str): Skill from resume

        Returns:
            bool: Whether skills match
        """
        required_skill = required_skill.lower()
        resume_skill = resume_skill.lower()

        # Direct match
        if required_skill == resume_skill:
            return True

        # Partial match (one contains the other)
        if required_skill in resume_skill or resume_skill in required_skill:
            return True

        # Common variations
        variations = {
            "javascript": ["js", "java script"],
            "node.js": ["nodejs", "node js"],
            "react": ["reactjs", "react js"],
            "python": ["python3", "python 3"],
            "sql": ["mysql", "postgresql", "database"],
            "database": ["sql", "mysql", "postgresql", "mongodb"]
        }

        # Check variations
        if required_skill in variations:
            for variation in variations[required_skill]:
                if variation in resume_skill or resume_skill in variation:
                    return True

        if resume_skill in variations:
            for variation in variations[resume_skill]:
                if variation in required_skill or required_skill in variation:
                    return True

        return False

    def _generate_recommendations(self, missing_skills):
        """
        Generate improvement recommendations for missing skills

        Args:
            missing_skills (list): List of missing skills

        Returns:
            list: Recommendations for improvement
        """
        recommendations = []

        # Categorize missing skills for better recommendations
        tech_skills = ["python", "javascript", "java", "react", "node.js", "sql", "html", "css", "docker", "aws"]
        data_skills = ["statistics", "machine learning", "data visualization", "pandas", "numpy"]
        soft_skills = ["communication", "leadership", "problem solving", "teamwork"]

        for skill in missing_skills:
            if skill in tech_skills:
                recommendations.append(f"Take online courses or tutorials to learn {skill.title()}. Consider platforms like Coursera, Udemy, or freeCodeCamp.")
            elif skill in data_skills:
                recommendations.append(f"Practice {skill.title()} with real datasets. Kaggle competitions are great for hands-on experience.")
            elif skill in soft_skills:
                recommendations.append(f"Join professional groups or volunteer opportunities to develop your {skill.title()} skills.")
            else:
                recommendations.append(f"Research learning resources for {skill.title()} and create a study plan.")

        # If no specific recommendations, provide general advice
        if not recommendations and missing_skills:
            recommendations.append("Create a learning plan to acquire the missing skills through online courses, books, or hands-on projects.")
            recommendations.append("Consider finding a mentor or joining communities related to your target role.")
            recommendations.append("Build projects that demonstrate your proficiency in these areas.")

        return recommendations

    def get_role_requirements(self, role_name):
        """
        Get detailed requirements for a specific role

        Args:
            role_name (str): Name of the role

        Returns:
            dict: Role requirements or None if not found
        """
        for role in self.job_roles_data:
            if role.get("role", "").lower() == role_name.lower():
                return {
                    "role": role.get("role"),
                    "category": role.get("category"),
                    "skills": role.get("skills", []),
                    "difficulty_distribution": role.get("difficulty_distribution", {})
                }
        return None

def main():
    """Main function for testing"""
    analyzer = SkillGapAnalyzer()

    # Example usage
    sample_resume_skills = {
        "Programming Languages": ["Python", "JavaScript"],
        "Web Technologies": ["React", "HTML", "CSS"],
        "Databases": ["SQL"]
    }

    gap_analysis = analyzer.analyze_skill_gaps(sample_resume_skills, "Full Stack Developer")

    print("Skill Gap Analysis:")
    print(json.dumps(gap_analysis, indent=2))

if __name__ == "__main__":
    main()