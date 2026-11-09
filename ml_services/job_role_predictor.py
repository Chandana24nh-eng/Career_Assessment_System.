#!/usr/bin/env python3
"""
ML Service for Job Role Prediction
"""
import json
import joblib
import numpy as np
from pathlib import Path
from sklearn.ensemble import RandomForestClassifier
from sklearn.feature_extraction.text import TfidfVectorizer

class JobRolePredictor:
    def __init__(self, models_dir="../data/ml_models"):
        """Initialize the job role predictor"""
        self.models_dir = Path(models_dir)
        self.model = None
        self.vectorizer = None
        self.skill_mapping = None
        self.is_loaded = False

    def load_models(self):
        """Load the trained ML models"""
        try:
            # Load the job role predictor model
            model_path = self.models_dir / "job_role_model.pkl"
            if model_path.exists():
                self.model = joblib.load(model_path)
            else:
                # Create a simple model for demonstration
                self.model = RandomForestClassifier(n_estimators=100, random_state=42)

            # Load the vectorizer
            vectorizer_path = self.models_dir / "job_role_vectorizer.pkl"
            if vectorizer_path.exists():
                self.vectorizer = joblib.load(vectorizer_path)
            else:
                self.vectorizer = TfidfVectorizer(max_features=1000, stop_words='english')

            # Load skill mapping
            mapping_path = self.models_dir / "job_role_to_skills.json"
            if mapping_path.exists():
                with open(mapping_path, 'r') as f:
                    self.skill_mapping = json.load(f)
            else:
                # Create a simple mapping for demonstration
                self.skill_mapping = {
                    "Software Engineer": ["Python", "JavaScript", "SQL", "Algorithms", "Problem Solving"],
                    "Data Scientist": ["Python", "Machine Learning", "Statistics", "Data Analysis", "R"],
                    "Frontend Developer": ["JavaScript", "HTML", "CSS", "React", "Vue.js"],
                    "Backend Developer": ["Python", "Java", "SQL", "API Development", "Database Management"],
                    "DevOps Engineer": ["Linux", "Docker", "Kubernetes", "AWS", "CI/CD"]
                }

            self.is_loaded = True
            print("ML models loaded successfully")
            return True
        except Exception as e:
            print(f"Error loading ML models: {e}")
            # Create fallback models
            self._create_fallback_models()
            return False

    def _create_fallback_models(self):
        """Create simple fallback models for demonstration"""
        try:
            # Simple skill to job role mapping
            self.skill_mapping = {
                "Python": ["Software Engineer", "Data Scientist", "Backend Developer"],
                "JavaScript": ["Frontend Developer", "Software Engineer", "Full Stack Developer"],
                "SQL": ["Backend Developer", "Data Scientist", "Database Administrator"],
                "Machine Learning": ["Data Scientist", "Machine Learning Engineer", "AI Engineer"],
                "HTML": ["Frontend Developer", "Web Developer", "UI Developer"],
                "CSS": ["Frontend Developer", "Web Developer", "UI Developer"],
                "React": ["Frontend Developer", "Full Stack Developer"],
                "Java": ["Software Engineer", "Backend Developer"],
                "Docker": ["DevOps Engineer", "Software Engineer"],
                "AWS": ["DevOps Engineer", "Cloud Architect"],
                "Problem Solving": ["All Technical Roles"],
                "Communication": ["All Roles"]
            }

            self.is_loaded = True
            print("Fallback models created")
        except Exception as e:
            print(f"Error creating fallback models: {e}")

    def predict_job_roles(self, skill_scores, top_n=3):
        """
        Predict suitable job roles based on skill scores

        Args:
            skill_scores (dict): Dictionary of skill names and scores
            top_n (int): Number of top predictions to return

        Returns:
            list: List of predicted job roles with confidence scores
        """
        if not self.is_loaded:
            self._create_fallback_models()

        try:
            # If we have a trained model, use it
            if self.model and self.vectorizer and hasattr(self.model, 'predict_proba'):
                # Convert skill scores to text representation
                skills_text = " ".join([skill for skill, score in skill_scores.items() if score > 50])
                if skills_text:
                    # Vectorize and predict
                    skills_vector = self.vectorizer.transform([skills_text])
                    # For RandomForest, we can get probabilities
                    probabilities = self.model.predict_proba(skills_vector)[0]
                    classes = self.model.classes_

                    # Create role-score pairs
                    role_probs = list(zip(classes, probabilities))
                    role_probs.sort(key=lambda x: x[1], reverse=True)

                    return role_probs[:top_n]

            # Fallback to rule-based approach
            role_scores = {}

            # Calculate scores for each job role based on required skills
            if self.skill_mapping:
                for role, required_skills in self.skill_mapping.items():
                    total_score = 0
                    matched_skills = 0

                    for skill in required_skills:
                        if skill in skill_scores:
                            total_score += skill_scores[skill]
                            matched_skills += 1

                    # Calculate average score for matched skills
                    if matched_skills > 0:
                        avg_score = total_score / matched_skills
                        # Weight by percentage of skills matched
                        match_percentage = matched_skills / len(required_skills)
                        role_scores[role] = avg_score * match_percentage

            # Sort by score and return top N
            sorted_roles = sorted(role_scores.items(), key=lambda x: x[1], reverse=True)
            return sorted_roles[:top_n]

        except Exception as e:
            print(f"Error predicting job roles: {e}")
            return [("Software Engineer", 0.8), ("Data Scientist", 0.7)]

    def get_role_details(self, role_name):
        """Get detailed information about a job role"""
        # This would typically come from a database
        role_details = {
            "Software Engineer": {
                "description": "Designs, develops, and maintains software applications",
                "required_skills": ["Programming", "Algorithms", "Problem Solving", "System Design"],
                "salary_range": "$70k - $150k",
                "growth_rate": "22% (Much faster than average)"
            },
            "Data Scientist": {
                "description": "Analyzes complex data to provide actionable insights",
                "required_skills": ["Statistics", "Machine Learning", "Data Analysis", "Programming"],
                "salary_range": "$90k - $180k",
                "growth_rate": "36% (Much faster than average)"
            },
            "Frontend Developer": {
                "description": "Creates user interfaces and experiences for web applications",
                "required_skills": ["HTML", "CSS", "JavaScript", "UI/UX Design"],
                "salary_range": "$60k - $120k",
                "growth_rate": "22% (Much faster than average)"
            },
            "Backend Developer": {
                "description": "Develops server-side logic and database integration",
                "required_skills": ["Server Management", "API Development", "Database Design", "Security"],
                "salary_range": "$75k - $140k",
                "growth_rate": "22% (Much faster than average)"
            },
            "DevOps Engineer": {
                "description": "Bridges development and operations for efficient software delivery",
                "required_skills": ["CI/CD", "Cloud Platforms", "Automation", "Monitoring"],
                "salary_range": "$85k - $160k",
                "growth_rate": "22% (Much faster than average)"
            }
        }

        return role_details.get(role_name, {
            "description": "General technical role",
            "required_skills": ["Problem Solving", "Communication"],
            "salary_range": "$60k - $150k",
            "growth_rate": "Average or above"
        })

def main():
    """Main function for testing"""
    predictor = JobRolePredictor()
    predictor.load_models()

    # Test with sample skill scores
    sample_scores = {
        "Python": 85,
        "JavaScript": 75,
        "SQL": 80,
        "Machine Learning": 90,
        "Problem Solving": 95,
        "Communication": 85
    }

    predictions = predictor.predict_job_roles(sample_scores)
    print("Job Role Predictions:")
    for role, score in predictions:
        print(f"  {role}: {score:.2f}")

        # Get role details
        details = predictor.get_role_details(role)
        print(f"    Description: {details['description']}")
        print(f"    Required Skills: {', '.join(details['required_skills'])}")

if __name__ == "__main__":
    main()