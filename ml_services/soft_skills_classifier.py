#!/usr/bin/env python3
"""
ML Service for Soft Skills Classification
Detects soft skills like confidence, leadership, teamwork from text answers
"""
import json
import sys
import re
from collections import defaultdict
from flask import Flask, request, jsonify
from flask_cors import CORS

class SoftSkillsClassifier:
    def __init__(self):
        """Initialize the soft skills classifier"""
        self.is_loaded = False
        # Define soft skill indicators and their keywords
        self.soft_skill_keywords = {
            "communication": [
                "communicate", "express", "explain", "clarify", "listen", "discuss",
                "conversation", "dialogue", "articulate", "present", "speak", "talk"
            ],
            "leadership": [
                "lead", "manage", "guide", "direct", "supervise", "mentor", "coach",
                "delegate", "motivate", "inspire", "vision", "strategy", "decide"
            ],
            "teamwork": [
                "collaborate", "cooperate", "work together", "team", "group", "support",
                "help", "assist", "contribute", "participate", "share", "unite"
            ],
            "problem_solving": [
                "solve", "analyze", "investigate", "research", "identify", "resolve",
                "approach", "strategy", "solution", "tackle", "address", "fix"
            ],
            "adaptability": [
                "adapt", "adjust", "flexible", "change", "modify", "pivot", "evolve",
                "responsive", "accommodate", "shift", "transition", "embrace"
            ],
            "time_management": [
                "schedule", "plan", "organize", "prioritize", "deadline", "efficient",
                "productivity", "focus", "manage time", "timeline", "structure", "routine"
            ],
            "creativity": [
                "innovate", "creative", "idea", "imagine", "invent", "design", "unique",
                "original", "think outside box", "brainstorm", "novel", "artistic"
            ],
            "emotional_intelligence": [
                "empathy", "understand", "feel", "emotion", "aware", "sensitive",
                "compassionate", "perceptive", "intuitive", "relate", "connect", "sympathetic"
            ]
        }

    def load_model(self):
        """Load the classifier model (in this case, initialize keyword sets)"""
        try:
            # Convert lists to sets for faster lookup
            self.keyword_sets = {skill: set(keywords) for skill, keywords in self.soft_skill_keywords.items()}
            self.is_loaded = True
            print("Soft skills classifier loaded successfully")
            return True
        except Exception as e:
            print(f"Error loading soft skills classifier: {e}")
            return False

    def classify_soft_skills(self, text):
        """
        Classify soft skills present in the text

        Args:
            text (str): The text to analyze

        Returns:
            dict: Soft skills detected with confidence scores
        """
        if not self.is_loaded:
            self.load_model()

        try:
            # Normalize text
            text_lower = text.lower()

            # Detect soft skills
            detected_skills = {}

            for skill, keywords in self.keyword_sets.items():
                # Count keyword matches
                matches = 0
                for keyword in keywords:
                    # Use word boundaries for more accurate matching
                    if re.search(r'\b' + re.escape(keyword) + r'\b', text_lower):
                        matches += 1

                # Calculate confidence score (0-100)
                if len(keywords) > 0:
                    confidence = min(100, (matches / len(keywords)) * 100)
                else:
                    confidence = 0

                # Only include skills with some confidence
                if confidence > 10:
                    detected_skills[skill] = round(confidence, 2)

            return {
                "detected_skills": detected_skills,
                "total_skills_detected": len(detected_skills),
                "feedback": self._generate_feedback(detected_skills)
            }
        except Exception as e:
            print(f"Error classifying soft skills: {e}")
            return {
                "detected_skills": {},
                "total_skills_detected": 0,
                "feedback": "Unable to analyze soft skills due to processing error."
            }

    def _generate_feedback(self, detected_skills):
        """Generate feedback based on detected skills"""
        if not detected_skills:
            return "No prominent soft skills detected. Consider expressing more about teamwork, communication, or problem-solving."

        # Sort skills by confidence
        sorted_skills = sorted(detected_skills.items(), key=lambda x: x[1], reverse=True)
        top_skills = sorted_skills[:3]  # Top 3 skills

        feedback_parts = ["Strong soft skills detected:"]
        for skill, confidence in top_skills:
            skill_name = skill.replace('_', ' ').title()
            feedback_parts.append(f"- {skill_name} ({confidence}% confidence)")

        return " ".join(feedback_parts)

# Flask app for the microservice
app = Flask(__name__)
CORS(app)
classifier = SoftSkillsClassifier()

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({"status": "healthy", "service": "soft-skills-classifier"})

@app.route('/detect_soft_skills', methods=['POST'])
def detect_soft_skills():
    """Detect soft skills in a text response"""
    try:
        data = request.get_json()

        text = data.get('text', '')

        if not text:
            return jsonify({"error": "Text is required"}), 400

        # Classify soft skills
        result = classifier.classify_soft_skills(text)

        return jsonify(result)

    except Exception as e:
        return jsonify({"error": str(e)}), 500

def main():
    """Main function to run the service"""
    print("Loading soft skills classifier...")
    if classifier.load_model():
        print("Starting Flask server on port 5002...")
        app.run(host='0.0.0.0', port=5002, debug=False)
    else:
        print("Failed to load classifier")
        sys.exit(1)

if __name__ == "__main__":
    main()