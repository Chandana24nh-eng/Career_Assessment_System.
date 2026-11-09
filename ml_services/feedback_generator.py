#!/usr/bin/env python3
"""
ML Service for Feedback Generation
Converts numerical results into natural language feedback
"""
import json
import sys
from flask import Flask, request, jsonify
from flask_cors import CORS

class FeedbackGenerator:
    def __init__(self):
        """Initialize the feedback generator"""
        self.is_loaded = True

    def generate_feedback(self, scores, strengths=None, weaknesses=None):
        """
        Generate natural language feedback from scores and traits

        Args:
            scores (dict): Dictionary containing various scores
            strengths (list): List of strength traits
            weaknesses (list): List of weakness traits

        Returns:
            dict: Generated feedback
        """
        try:
            # Extract key scores
            overall_score = scores.get('overall_score', 0)
            technical_score = scores.get('technical_score', 0)
            communication_score = scores.get('communication_score', 0)

            # Generate overall performance feedback
            performance_feedback = self._generate_performance_feedback(overall_score)

            # Generate skill-specific feedback
            skill_feedback = self._generate_skill_feedback(technical_score, communication_score)

            # Generate trait feedback if provided
            trait_feedback = ""
            if strengths or weaknesses:
                trait_feedback = self._generate_trait_feedback(strengths, weaknesses)

            # Generate improvement suggestions
            improvement_suggestions = self._generate_improvement_suggestions(
                overall_score, technical_score, communication_score
            )

            # Combine all feedback
            full_feedback = "\n".join([
                performance_feedback,
                skill_feedback,
                trait_feedback,
                improvement_suggestions
            ]).strip()

            return {
                "feedback_text": full_feedback,
                "summary": self._generate_summary(overall_score),
                "recommendations": self._generate_recommendations(overall_score)
            }
        except Exception as e:
            print(f"Error generating feedback: {e}")
            return {
                "feedback_text": "We were unable to generate detailed feedback at this time. Please try again later.",
                "summary": "Feedback generation error",
                "recommendations": ["Try submitting your response again"]
            }

    def _generate_performance_feedback(self, score):
        """Generate feedback based on overall performance score"""
        if score >= 90:
            return "Outstanding performance! Your responses demonstrate exceptional knowledge and skills."
        elif score >= 80:
            return "Strong performance overall. You've shown solid understanding and capability."
        elif score >= 70:
            return "Good performance with some areas for improvement. You have a solid foundation."
        elif score >= 60:
            return "Adequate performance. With some focused effort, you can significantly improve."
        else:
            return "Needs improvement. Focus on building core competencies and practicing responses."

    def _generate_skill_feedback(self, technical_score, communication_score):
        """Generate feedback on specific skills"""
        feedback_parts = ["Skill Assessment:"]

        # Technical skills feedback
        if technical_score >= 85:
            feedback_parts.append("- Excellent technical knowledge and problem-solving ability.")
        elif technical_score >= 70:
            feedback_parts.append("- Solid technical foundation with good problem-solving skills.")
        elif technical_score >= 50:
            feedback_parts.append("- Basic technical understanding. Continue building your knowledge base.")
        else:
            feedback_parts.append("- Technical skills need significant development. Focus on fundamentals.")

        # Communication skills feedback
        if communication_score >= 85:
            feedback_parts.append("- Exceptional communication skills. Clear, articulate, and persuasive.")
        elif communication_score >= 70:
            feedback_parts.append("- Good communication with clear expression of ideas.")
        elif communication_score >= 50:
            feedback_parts.append("- Adequate communication skills. Work on clarity and structure.")
        else:
            feedback_parts.append("- Communication skills need improvement. Practice organizing your thoughts.")

        return "\n".join(feedback_parts)

    def _generate_trait_feedback(self, strengths, weaknesses):
        """Generate feedback based on personality traits"""
        if not strengths and not weaknesses:
            return ""

        feedback_parts = ["Personal Attributes:"]

        if strengths:
            feedback_parts.append(f"- Strengths: {', '.join(strengths[:3])}")

        if weaknesses:
            feedback_parts.append(f"- Areas for growth: {', '.join(weaknesses[:3])}")

        return "\n".join(feedback_parts)

    def _generate_improvement_suggestions(self, overall_score, technical_score, communication_score):
        """Generate specific improvement suggestions"""
        suggestions = ["Improvement Suggestions:"]

        # Overall score suggestions
        if overall_score < 70:
            suggestions.append("- Review fundamental concepts in your field")
            suggestions.append("- Practice explaining technical concepts clearly")

        # Technical score suggestions
        if technical_score < 70:
            suggestions.append("- Study core technical concepts and terminology")
            suggestions.append("- Practice solving problems step by step")

        # Communication score suggestions
        if communication_score < 70:
            suggestions.append("- Organize your thoughts before responding")
            suggestions.append("- Use specific examples to illustrate points")
            suggestions.append("- Practice clear and concise explanations")

        return "\n".join(suggestions)

    def _generate_summary(self, score):
        """Generate a brief summary"""
        if score >= 90:
            return "Exceptional Performance"
        elif score >= 80:
            return "Strong Performance"
        elif score >= 70:
            return "Good Performance"
        elif score >= 60:
            return "Adequate Performance"
        else:
            return "Needs Improvement"

    def _generate_recommendations(self, score):
        """Generate recommendations based on score"""
        if score >= 80:
            return [
                "Continue advanced learning in your field",
                "Consider mentoring others to reinforce your knowledge",
                "Explore specialized areas of interest"
            ]
        elif score >= 60:
            return [
                "Focus on strengthening core competencies",
                "Practice explaining concepts to build confidence",
                "Seek feedback from peers and mentors"
            ]
        else:
            return [
                "Review fundamental concepts in your field",
                "Practice basic problem-solving techniques",
                "Consider additional training or coursework"
            ]

# Flask app for the microservice
app = Flask(__name__)
CORS(app)
generator = FeedbackGenerator()

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({"status": "healthy", "service": "feedback-generator"})

@app.route('/generate_feedback', methods=['POST'])
def generate_feedback():
    """Generate feedback from scores and traits"""
    try:
        data = request.get_json()

        scores = data.get('scores', {})
        strengths = data.get('strengths', [])
        weaknesses = data.get('weaknesses', [])

        # Generate feedback
        result = generator.generate_feedback(scores, strengths, weaknesses)

        return jsonify(result)

    except Exception as e:
        return jsonify({"error": str(e)}), 500

def main():
    """Main function to run the service"""
    print("Starting feedback generator service...")
    print("Starting Flask server on port 5004...")
    app.run(host='0.0.0.0', port=5004, debug=False)

if __name__ == "__main__":
    main()