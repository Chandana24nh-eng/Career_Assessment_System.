#!/usr/bin/env python3
"""
Main AI Career Coach Bot Service
Integrates all components to provide career coaching based on resume analysis
"""
import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

import json
from flask import Flask, request, jsonify
from flask_cors import CORS
from career_coach_bot.resume_parser import ResumeParser
from career_coach_bot.skill_gap_analyzer import SkillGapAnalyzer
from career_coach_bot.job_availability_engine import JobAvailabilityEngine
from ml_services.job_role_predictor import JobRolePredictor

class CareerCoachBot:
    def __init__(self):
        """Initialize the career coach bot"""
        self.resume_parser = ResumeParser()
        self.skill_gap_analyzer = SkillGapAnalyzer()
        self.job_engine = JobAvailabilityEngine()
        self.job_role_predictor = JobRolePredictor()
        self.job_role_predictor.load_models()

    def process_resume(self, resume_input, input_type="text"):
        """
        Process a resume and provide career coaching

        Args:
            resume_input (str): Resume text or file path
            input_type (str): "text" or "pdf"

        Returns:
            dict: Career coaching results
        """
        try:
            # 1. Parse the resume
            if input_type == "pdf":
                parsed_resume = self.resume_parser.parse_pdf_resume(resume_input)
            else:
                parsed_resume = self.resume_parser.parse_resume_text(resume_input)

            if "error" in parsed_resume:
                return {"error": parsed_resume["error"]}

            # 2. Extract skills and convert to format for job role prediction
            resume_skills = self._convert_skills_for_prediction(parsed_resume["skills"])

            # 3. Predict job roles
            predicted_roles = self.job_role_predictor.predict_job_roles(resume_skills, top_n=5)

            # 4. Get detailed information for top predicted role
            top_role = predicted_roles[0][0] if predicted_roles else "Software Engineer"
            role_details = self.job_role_predictor.get_role_details(top_role)

            # 5. Analyze skill gaps for top role
            gap_analysis = self.skill_gap_analyzer.analyze_skill_gaps(
                parsed_resume["skills"],
                top_role
            )

            # 6. Find matching job opportunities
            matching_jobs = self.job_engine.match_jobs_to_resume(parsed_resume, top_n=5)

            # 7. Compile results
            results = {
                "success": True,
                "resume_analysis": parsed_resume,
                "predicted_roles": [
                    {"role": role, "confidence": float(score)}
                    for role, score in predicted_roles
                ],
                "top_role_details": role_details,
                "skill_gap_analysis": gap_analysis,
                "job_opportunities": [
                    {
                        "job": match["job"],
                        "match_score": match["combined_score"],
                        "skill_match_score": match["skill_match_score"]
                    }
                    for match in matching_jobs
                ]
            }

            return results

        except Exception as e:
            return {"error": f"Error processing resume: {str(e)}"}

    def _convert_skills_for_prediction(self, resume_skills):
        """
        Convert resume skills to format suitable for job role prediction

        Args:
            resume_skills (dict): Skills from resume parser

        Returns:
            dict: Skills in format for prediction model
        """
        # Convert categorized skills to a flat scored format
        skill_scores = {}

        # Assign scores based on category importance
        category_weights = {
            "Programming Languages": 1.0,
            "Web Technologies": 1.0,
            "Databases": 0.9,
            "Cloud & DevOps": 0.9,
            "Data Science & ML": 1.0,
            "Mobile Development": 0.8,
            "Leadership": 0.8,
            "Communication": 0.7,
            "Project Management": 0.8,
            "Problem Solving": 0.9,
            "Additional Skills": 0.6
        }

        base_score = 80  # Base score for found skills

        for category, skills in resume_skills.items():
            weight = category_weights.get(category, 0.7)  # Default weight
            if isinstance(skills, list):
                for skill in skills:
                    skill_scores[skill] = int(base_score * weight)
            else:
                skill_scores[skills] = int(base_score * weight)

        return skill_scores

# Flask app for the microservice
app = Flask(__name__)
CORS(app)
career_coach = CareerCoachBot()

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({"status": "healthy", "service": "career-coach-bot"})

@app.route('/analyze_resume', methods=['POST'])
def analyze_resume():
    """Analyze a resume and provide career coaching"""
    try:
        data = request.get_json()

        resume_text = data.get('resume_text')
        resume_file = data.get('resume_file')  # For PDF file path

        if not resume_text and not resume_file:
            return jsonify({"error": "Either resume_text or resume_file is required"}), 400

        # Process the resume
        if resume_file:
            results = career_coach.process_resume(resume_file, input_type="pdf")
        else:
            results = career_coach.process_resume(resume_text, input_type="text")

        return jsonify(results)

    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/get_role_details', methods=['POST'])
def get_role_details():
    """Get detailed information about a specific job role"""
    try:
        data = request.get_json()
        role_name = data.get('role_name')

        if not role_name:
            return jsonify({"error": "role_name is required"}), 400

        role_details = career_coach.job_role_predictor.get_role_details(role_name)

        return jsonify({
            "role": role_name,
            "details": role_details
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/analyze_skill_gaps', methods=['POST'])
def analyze_skill_gaps():
    """Analyze skill gaps for a specific role"""
    try:
        data = request.get_json()
        resume_skills = data.get('resume_skills')
        target_role = data.get('target_role')

        if not resume_skills or not target_role:
            return jsonify({"error": "resume_skills and target_role are required"}), 400

        gap_analysis = career_coach.skill_gap_analyzer.analyze_skill_gaps(
            resume_skills,
            target_role
        )

        return jsonify(gap_analysis)

    except Exception as e:
        return jsonify({"error": str(e)}), 500

def main():
    """Main function to run the service"""
    print("Starting AI Career Coach Bot service...")
    print("Service will be available at http://localhost:5006")
    app.run(host='0.0.0.0', port=5006, debug=False)

if __name__ == "__main__":
    main()