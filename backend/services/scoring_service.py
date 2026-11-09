from typing import Dict, Any

class ScoringService:
    """Service for calculating final scores based on round weights and evaluation results"""

    def __init__(self):
        # Per round weighting (technical track)
        self.technical_weights = {
            1: 0.15,  # MCQ
            2: 0.45,  # Coding
            3: 0.30,  # Problem-solving
            4: 0.10   # HR
        }

        # Per round weighting (non-technical track)
        self.non_technical_weights = {
            1: 0.25,  # Personality
            2: 0.30,  # Situational
            3: 0.25,  # Communication
            4: 0.20   # Logical
        }

    def calculate_round_score(self, question_type: str, evaluation_result: Dict[str, Any]) -> float:
        """
        Calculate score for a single question based on its type and evaluation result

        Args:
            question_type (str): Type of question (mcq, coding, text, etc.)
            evaluation_result (Dict): Result from evaluation service

        Returns:
            float: Score between 0.0 and 100.0
        """
        if question_type == "mcq":
            # MCQ: 1 or 0 (convert to percentage)
            return evaluation_result.get("score", 0) * 100
        elif question_type == "coding":
            # Coding: correctness (0–70) + performance/efficiency (0–30)
            return min(evaluation_result.get("score", 0) * 100, 100)
        else:
            # Open answer: 0–100 scaled by rubric
            return min(evaluation_result.get("score", 0) * 100, 100)

    def calculate_final_score(self, session_scores: Dict[str, float], track: str) -> Dict[str, Any]:
        """
        Calculate final interview score based on round weights

        Args:
            session_scores (Dict): Scores for each round {"round1": 85.5, "round2": 92.0, ...}
            track (str): Interview track (technical/non-technical)

        Returns:
            Dict: Final score calculation with breakdown
        """
        weights = self.technical_weights if track == "technical" else self.non_technical_weights

        total_score = 0.0
        weighted_breakdown = {}

        for round_key, score in session_scores.items():
            # Extract round number from key (e.g., "round1" -> 1)
            try:
                round_num = int(round_key.replace("round", ""))
                weight = weights.get(round_num, 0)
                weighted_score = score * weight
                total_score += weighted_score
                weighted_breakdown[round_key] = {
                    "raw_score": score,
                    "weight": weight,
                    "weighted_score": round(weighted_score, 2)
                }
            except ValueError:
                # Skip invalid round keys
                continue

        # Determine pass status (example threshold)
        pass_threshold = 70.0
        passed = total_score >= pass_threshold

        return {
            "total_score": round(total_score, 2),
            "passed": passed,
            "pass_threshold": pass_threshold,
            "breakdown": weighted_breakdown,
            "recommendation": self._generate_recommendation(total_score, track)
        }

    def _generate_recommendation(self, score: float, track: str) -> str:
        """Generate recommendation based on final score"""
        if score >= 90:
            if track == "technical":
                return "Excellent technical skills. Well-suited for senior technical roles."
            else:
                return "Outstanding soft skills. Ideal for leadership positions."
        elif score >= 75:
            if track == "technical":
                return "Strong technical foundation. Good fit for mid-level technical roles."
            else:
                return "Solid interpersonal skills. Suitable for managerial positions."
        elif score >= 60:
            if track == "technical":
                return "Adequate technical skills. Consider additional training for technical roles."
            else:
                return "Basic soft skills demonstrated. Recommend soft skills development."
        else:
            if track == "technical":
                return "Significant gaps in technical knowledge. Recommend foundational training."
            else:
                return "Needs improvement in communication and interpersonal skills."

# Global scoring service instance
scoring_service = ScoringService()