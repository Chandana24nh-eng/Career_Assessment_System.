class RecommendationEngine:
    """Engine for predicting best career paths using ML and rule-based mapping"""

    def __init__(self):
        """Initialize the recommendation engine"""
        # Load job role to skills mapping
        self.job_role_skills_mapping = self._load_mapping_data()

    def _load_mapping_data(self):
        """
        Load job role to skills mapping data

        Returns:
            dict: Mapping of job roles to required skills
        """
        # In a real implementation, this would load from a database or file
        # For now, we'll use sample data
        return {
            'Software Engineer': ['Python', 'JavaScript', 'SQL', 'Git', 'RESTful APIs'],
            'Data Scientist': ['Python', 'R', 'SQL', 'Machine Learning', 'Statistics'],
            'Frontend Developer': ['HTML', 'CSS', 'JavaScript', 'React', 'Vue.js'],
            'Backend Developer': ['Python', 'Java', 'SQL', 'NoSQL', 'API Development'],
            'Full Stack Developer': ['HTML', 'CSS', 'JavaScript', 'Python', 'SQL', 'React'],
            'DevOps Engineer': ['Linux', 'Docker', 'Kubernetes', 'CI/CD', 'AWS'],
            'Project Manager': ['Leadership', 'Communication', 'Project Management', 'Strategic Planning'],
            'Business Analyst': ['Communication', 'Data Analysis', 'Requirements Gathering', 'Process Modeling'],
            'Product Manager': ['Product Strategy', 'Market Research', 'User Experience', 'Communication'],
            'Marketing Manager': ['Digital Marketing', 'Content Strategy', 'SEO/SEM', 'Analytics']
        }

    def predict_best_roles(self, user_skills, user_scores):
        """
        Predict best-fit roles using ML + rule-based mapping

        Args:
            user_skills (list): List of user's skills
            user_scores (dict): Dictionary of skill names and scores

        Returns:
            list: Recommended job roles with confidence scores
        """
        recommendations = []

        # For each job role, calculate match score
        for role, required_skills in self.job_role_skills_mapping.items():
            # Calculate match percentage
            matching_skills = [skill for skill in required_skills if skill in user_skills]
            match_percentage = (len(matching_skills) / len(required_skills)) * 100 if required_skills else 0

            # Calculate average proficiency for matching skills
            total_proficiency = 0
            for skill in matching_skills:
                total_proficiency += user_scores.get(skill, 50)  # Default to 50 if not found

            avg_proficiency = (total_proficiency / len(matching_skills)) if matching_skills else 0

            # Combined confidence score (50% match, 50% proficiency)
            confidence = ((match_percentage / 100) * 0.5 + (avg_proficiency / 100) * 0.5)

            # Only recommend roles with at least 30% confidence
            if confidence >= 0.3:
                recommendations.append({
                    'role': role,
                    'confidence': round(confidence, 2),
                    'matchPercentage': round(match_percentage, 2),
                    'skillsToImprove': [skill for skill in required_skills if skill not in user_skills]
                })

        # Sort by confidence score (descending)
        recommendations.sort(key=lambda x: x['confidence'], reverse=True)

        return recommendations[:5]  # Return top 5 recommendations

# Singleton instance
recommendation_engine = RecommendationEngine()