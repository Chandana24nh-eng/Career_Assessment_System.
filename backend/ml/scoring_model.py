class ScoringModel:
    """Model for combining all scores and generating overall assessment results"""

    def __init__(self):
        """Initialize the scoring model"""
        pass

    def calculate_overall_score(self, mcq_score, coding_score, communication_score):
        """
        Calculate overall assessment score

        Args:
            mcq_score (float): Score from multiple choice questions (0-100)
            coding_score (float): Score from coding tasks (0-100)
            communication_score (float): Score from communication assessment (0-100)

        Returns:
            float: Overall score (0-100)
        """
        # Weighted average: 50% MCQ, 30% Coding, 20% Communication
        overall_score = (
            mcq_score * 0.5 +
            coding_score * 0.3 +
            communication_score * 0.2
        )
        return round(overall_score, 2)

    def calculate_skill_score(self, correct_answers, total_questions):
        """
        Calculate skill proficiency score

        Args:
            correct_answers (int): Number of correct answers
            total_questions (int): Total number of questions

        Returns:
            float: Skill score (0-100)
        """
        if total_questions == 0:
            return 0
        return round((correct_answers / total_questions) * 100, 2)

# Singleton instance
scoring_model = ScoringModel()