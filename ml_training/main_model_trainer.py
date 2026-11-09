#!/usr/bin/env python3
"""
Main ML Model Trainer for Career Assessment System
Trains a comprehensive model that handles both technical and non-technical job roles,
understands skills and questions, and integrates with the assessment system.
"""
import json
import pickle
import numpy as np
import pandas as pd
from pathlib import Path
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.ensemble import RandomForestClassifier
from sklearn.multioutput import MultiOutputClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, accuracy_score
from sentence_transformers import SentenceTransformer
import joblib
import os

class CareerAssessmentModelTrainer:
    def __init__(self, data_dir="../datasets", models_dir="../data/ml_models"):
        """Initialize the model trainer"""
        self.data_dir = Path(data_dir)
        self.models_dir = Path(models_dir)
        self.models_dir.mkdir(exist_ok=True)

        # Initialize models
        self.job_role_model = None
        self.skill_assessment_model = None
        self.question_understanding_model = None
        self.text_similarity_model = None
        self.vectorizers = {}

        # Load data
        self.job_roles_data = []
        self.questions_data = []
        self.responses_data = []

    def load_training_data(self):
        """Load all training data from datasets"""
        print("Loading training data...")

        # Load job roles data
        job_roles_file = self.data_dir / "job_roles.json"
        if job_roles_file.exists():
            with open(job_roles_file, 'r') as f:
                self.job_roles_data = json.load(f)
            print(f"Loaded {len(self.job_roles_data)} job roles")

        # Load questions data
        questions_file = self.data_dir / "questions_dataset.json"
        if questions_file.exists():
            with open(questions_file, 'r') as f:
                self.questions_data = json.load(f)
            print(f"Loaded {len(self.questions_data)} skills with questions")

        # Load responses data
        responses_file = self.data_dir / "responses_dataset.json"
        if responses_file.exists():
            with open(responses_file, 'r') as f:
                self.responses_data = json.load(f)
            print(f"Loaded {len(self.responses_data)} response samples")

        return len(self.job_roles_data) > 0 and len(self.questions_data) > 0

    def prepare_job_role_training_data(self):
        """Prepare training data for job role prediction"""
        print("Preparing job role training data...")

        # Create training samples
        X_skills = []
        y_roles = []

        # For each job role, create multiple training samples
        for role_data in self.job_roles_data:
            role = role_data["role"]
            skills = role_data["skills"]

            # Create multiple samples by varying skill combinations
            for i in range(min(5, len(skills))):  # Create up to 5 samples per role
                # Randomly select a subset of skills
                selected_skills = np.random.choice(skills, size=max(1, len(skills)-i), replace=False)

                # Create a skill vector (binary representation)
                skill_vector = " ".join(selected_skills)
                X_skills.append(skill_vector)
                y_roles.append(role)

        return X_skills, y_roles

    def train_job_role_model(self):
        """Train the job role prediction model"""
        print("Training job role prediction model...")

        # Prepare training data
        X_skills, y_roles = self.prepare_job_role_training_data()

        if len(X_skills) == 0:
            print("No training data available for job role model")
            return False

        # Vectorize skill data
        self.vectorizers['job_role'] = TfidfVectorizer(max_features=1000, stop_words='english')
        X_vectorized = self.vectorizers['job_role'].fit_transform(X_skills)

        # Train model
        self.job_role_model = RandomForestClassifier(n_estimators=100, random_state=42)
        self.job_role_model.fit(X_vectorized, y_roles)

        # Save model and vectorizer
        model_path = self.models_dir / "job_role_model.pkl"
        vectorizer_path = self.models_dir / "job_role_vectorizer.pkl"

        joblib.dump(self.job_role_model, model_path)
        joblib.dump(self.vectorizers['job_role'], vectorizer_path)

        print(f"Job role model saved to {model_path}")
        return True

    def prepare_skill_assessment_data(self):
        """Prepare training data for skill assessment"""
        print("Preparing skill assessment training data...")

        # Extract features from responses data
        X_features = []
        y_scores = []

        for response in self.responses_data:
            # Features: user answer length, keyword count, similarity to ideal answer
            user_answer = response.get("user_answer", "")
            ideal_answer = response.get("ideal_answer", "")
            score = response.get("score", 0.5)

            # Feature extraction
            answer_length = len(user_answer.split())
            word_count = len(user_answer.split())

            # Simple keyword matching (in a real implementation, this would be more sophisticated)
            keywords = ideal_answer.split()[:10]  # Take first 10 words as keywords
            keyword_matches = sum(1 for kw in keywords if kw.lower() in user_answer.lower())
            keyword_ratio = keyword_matches / len(keywords) if keywords else 0

            # Features vector
            features = [answer_length, word_count, keyword_ratio]
            X_features.append(features)
            y_scores.append(score)

        return np.array(X_features), np.array(y_scores)

    def train_skill_assessment_model(self):
        """Train the skill assessment model"""
        print("Training skill assessment model...")

        # Prepare training data
        X_features, y_scores = self.prepare_skill_assessment_data()

        if len(X_features) == 0:
            print("No training data available for skill assessment model")
            return False

        # For demonstration, we'll create a simple regression model
        # In a real implementation, this would be more sophisticated
        from sklearn.linear_model import LinearRegression

        self.skill_assessment_model = LinearRegression()
        self.skill_assessment_model.fit(X_features, y_scores)

        # Save model
        model_path = self.models_dir / "skill_assessment_model.pkl"
        joblib.dump(self.skill_assessment_model, model_path)

        print(f"Skill assessment model saved to {model_path}")
        return True

    def prepare_question_understanding_data(self):
        """Prepare training data for question understanding"""
        print("Preparing question understanding training data...")

        # Extract question texts and skills
        questions = []
        skills = []

        for skill_data in self.questions_data:
            skill_name = skill_data["skill"]
            for question in skill_data["questions"]:
                questions.append(question["question"])
                skills.append(skill_name)

        return questions, skills

    def train_question_understanding_model(self):
        """Train the question understanding model"""
        print("Training question understanding model...")

        # Prepare training data
        questions, skills = self.prepare_question_understanding_data()

        if len(questions) == 0:
            print("No training data available for question understanding model")
            return False

        # Vectorize questions
        self.vectorizers['question'] = TfidfVectorizer(max_features=1000, stop_words='english')
        X_vectorized = self.vectorizers['question'].fit_transform(questions)

        # Train model
        self.question_understanding_model = RandomForestClassifier(n_estimators=100, random_state=42)
        self.question_understanding_model.fit(X_vectorized, skills)

        # Save model and vectorizer
        model_path = self.models_dir / "question_understanding_model.pkl"
        vectorizer_path = self.models_dir / "question_vectorizer.pkl"

        joblib.dump(self.question_understanding_model, model_path)
        joblib.dump(self.vectorizers['question'], vectorizer_path)

        print(f"Question understanding model saved to {model_path}")
        return True

    def train_text_similarity_model(self):
        """Initialize the text similarity model (Sentence Transformers)"""
        print("Initializing text similarity model...")

        try:
            # Load pre-trained sentence transformer model
            self.text_similarity_model = SentenceTransformer('all-MiniLM-L6-v2')

            # Save model
            model_path = self.models_dir / "text_similarity_model"
            self.text_similarity_model.save(str(model_path))

            print(f"Text similarity model saved to {model_path}")
            return True
        except Exception as e:
            print(f"Error initializing text similarity model: {e}")
            return False

    def train_all_models(self):
        """Train all models in the system"""
        print("Starting comprehensive model training...")

        # Load training data
        if not self.load_training_data():
            print("Failed to load training data")
            return False

        # Train individual models
        success = True

        success &= self.train_job_role_model()
        success &= self.train_skill_assessment_model()
        success &= self.train_question_understanding_model()
        success &= self.train_text_similarity_model()

        if success:
            print("\n🎉 All models trained successfully!")
            print("Models are ready for integration with the career assessment system.")
        else:
            print("\n❌ Some models failed to train.")

        return success

    def create_model_metadata(self):
        """Create metadata file describing the trained models"""
        metadata = {
            "models": {
                "job_role_model": {
                    "description": "Predicts suitable job roles based on skill scores",
                    "file": "job_role_model.pkl",
                    "vectorizer": "job_role_vectorizer.pkl",
                    "type": "RandomForestClassifier",
                    "features": "TF-IDF vectorized skill combinations"
                },
                "skill_assessment_model": {
                    "description": "Assesses skill proficiency based on answer quality",
                    "file": "skill_assessment_model.pkl",
                    "type": "LinearRegression",
                    "features": "Answer length, word count, keyword ratio"
                },
                "question_understanding_model": {
                    "description": "Identifies the skill domain of questions",
                    "file": "question_understanding_model.pkl",
                    "vectorizer": "question_vectorizer.pkl",
                    "type": "RandomForestClassifier",
                    "features": "TF-IDF vectorized question text"
                },
                "text_similarity_model": {
                    "description": "Calculates semantic similarity between texts",
                    "file": "text_similarity_model",
                    "type": "SentenceTransformer",
                    "base_model": "all-MiniLM-L6-v2"
                }
            },
            "training_date": pd.Timestamp.now().isoformat(),
            "data_sources": [
                "datasets/job_roles.json",
                "datasets/questions_dataset.json",
                "datasets/responses_dataset.json"
            ]
        }

        metadata_path = self.models_dir / "model_metadata.json"
        with open(metadata_path, 'w') as f:
            json.dump(metadata, f, indent=2)

        print(f"Model metadata saved to {metadata_path}")

def main():
    """Main training function"""
    print("=== Career Assessment System - Main ML Model Training ===\n")

    # Initialize trainer
    trainer = CareerAssessmentModelTrainer()

    # Train all models
    success = trainer.train_all_models()

    if success:
        # Create metadata
        trainer.create_model_metadata()

        print("\n=== Training Complete ===")
        print("Next steps:")
        print("1. Models are saved in the data/ml_models directory")
        print("2. Update the ML services to use the new trained models")
        print("3. Test the integrated system with sample assessments")
    else:
        print("\n=== Training Failed ===")
        print("Please check the error messages above and fix issues before retrying.")

if __name__ == "__main__":
    main()