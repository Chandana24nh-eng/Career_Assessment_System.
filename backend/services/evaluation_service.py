"""
Evaluation Service
Handles comprehensive evaluation of candidate answers across all rounds including HR
"""
from typing import Dict, List, Any, Optional
from ml.hr_answer_scorer import hr_scorer

class EvaluationService:
    def __init__(self):
        self.hr_scorer = hr_scorer

    def evaluate_hr_answer(self, question_id: str, answer_text: str, question_category: Optional[str] = None) -> Dict[str, Any]:
        """
        Evaluate HR answer based on proper criteria

        Args:
            question_id: ID of the question
            answer_text: Text of the candidate's answer
            question_category: Category of the question (e.g., "Introduction & Communication")

        Returns:
            Dict containing score, label, status, feedback, and breakdown
        """
        # Use the HR scorer to evaluate the answer
        result = self.hr_scorer.predict_score(answer_text)
        return result

    def evaluate_voice_hr_answer(self, question_id: str, answer_data: Dict[str, Any], question_category: Optional[str] = None) -> Dict[str, Any]:
        """
        Evaluate voice HR answer with voice-specific metrics

        Args:
            question_id: ID of the question
            answer_data: Dict containing transcript, voice metrics, etc.
            question_category: Category of the question (e.g., "Introduction & Communication")

        Returns:
            Dict containing score, label, status, feedback, and breakdown
        """
        # Use the HR scorer to evaluate the voice answer with metrics
        result = self.hr_scorer.predict_voice_score(answer_data)
        return result

    def evaluate_mcq_answer(self, question_id: str, user_answer: str, correct_answer: str) -> Dict[str, Any]:
        """
        Evaluate MCQ answer

        Args:
            question_id: ID of the question
            user_answer: User's selected answer
            correct_answer: Correct answer

        Returns:
            Dict containing score and correctness
        """
        is_correct = user_answer.strip().lower() == correct_answer.strip().lower()
        score = 10.0 if is_correct else 0.0

        return {
            "score": score,
            "is_correct": is_correct,
            "label": "Correct" if is_correct else "Incorrect",
            "feedback": "Correct answer" if is_correct else "Incorrect answer"
        }

    def evaluate_coding_answer(self, question_id: str, user_code: str, expected_output: str) -> Dict[str, Any]:
        """
        Evaluate coding answer

        Args:
            question_id: ID of the question
            user_code: User's submitted code
            expected_output: Expected output

        Returns:
            Dict containing score and evaluation
        """
        # This would typically run the code and compare output
        # For now, returning a basic evaluation
        return {
            "score": 0.0,  # This would be calculated based on actual code execution
            "label": "Pending Execution",
            "feedback": "Code evaluation pending execution"
        }

    def evaluate_scenario_answer(self, question_id: str, answer_text: str) -> Dict[str, Any]:
        """
        Evaluate scenario answer (similar to HR but with different focus)

        Args:
            question_id: ID of the question
            answer_text: Text of the candidate's answer

        Returns:
            Dict containing score and evaluation
        """
        # Use a similar evaluation approach as HR answers but with scenario-specific criteria
        result = self.hr_scorer.evaluate_hr_answer(question_id, answer_text)
        return result

    def calculate_overall_score(self, round_scores: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Calculate overall score based on all round scores

        Args:
            round_scores: List of scores from different rounds

        Returns:
            Dict containing overall score and recommendations
        """
        if not round_scores:
            return {
                "overall_score": 0,
                "status": "INCOMPLETE",
                "recommendation": "Interview not completed"
            }

        total_score = sum(score.get('score', 0) for score in round_scores)
        avg_score = total_score / len(round_scores)

        # Determine status based on average score
        if avg_score >= 7:
            status = "PASS"
            recommendation = "Strong candidate, recommended for next round"
        elif avg_score >= 4:
            status = "HOLD"
            recommendation = "Average candidate, consider for alternative roles"
        else:
            status = "REJECT"
            recommendation = "Not recommended for this role"

        return {
            "overall_score": round(avg_score, 2),
            "status": status,
            "recommendation": recommendation,
            "breakdown": round_scores
        }

# Global evaluation service instance
evaluation_service = EvaluationService()