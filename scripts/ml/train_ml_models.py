import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report, accuracy_score
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.preprocessing import LabelEncoder
from sklearn.multioutput import MultiOutputClassifier
import json
import joblib
import os

def load_datasets():
    """Load all prepared ML datasets"""
    datasets = {}

    # Load job role-skill matrix
    datasets['job_role_skill_matrix'] = pd.read_csv('ml_datasets/job_role_skill_matrix.csv', index_col=0)

    # Load skill recommendation dataset
    datasets['skill_recommendation'] = pd.read_csv('ml_datasets/skill_recommendation_dataset.csv')

    # Load user proficiency dataset
    datasets['user_proficiency'] = pd.read_csv('ml_datasets/user_proficiency_dataset.csv')

    # Load career transition dataset
    datasets['career_transition'] = pd.read_csv('ml_datasets/career_transition_dataset.csv')

    return datasets

def train_job_role_predictor(datasets):
    """Train a model to predict job roles based on skills"""
    print("Training job role predictor...")

    # Use job role-skill matrix
    df = datasets['job_role_skill_matrix']

    # Prepare features (skills) and target (job roles)
    X = df.values  # Skill matrix
    y = df.index.values  # Job roles

    # Encode job roles as integers
    label_encoder = LabelEncoder()
    y_encoded = label_encoder.fit_transform(y)

    # Split data
    X_train, X_test, y_train, y_test = train_test_split(X, y_encoded, test_size=0.2, random_state=42)

    # Train model
    model = RandomForestClassifier(n_estimators=100, random_state=42)
    model.fit(X_train, y_train)

    # Evaluate
    y_pred = model.predict(X_test)
    accuracy = accuracy_score(y_test, y_pred)
    print(f"Job Role Predictor Accuracy: {accuracy:.4f}")

    # Save model and encoder
    joblib.dump(model, 'ml_models/job_role_predictor_model.pkl')
    joblib.dump(label_encoder, 'ml_models/job_role_label_encoder.pkl')

    return model, label_encoder

def train_skill_recommender(datasets):
    """Train a model to recommend skills based on job role descriptions"""
    print("Training skill recommender...")

    # Use skill recommendation dataset
    df = datasets['skill_recommendation']

    # For simplicity, we'll create a basic TF-IDF based recommender
    # In practice, you'd use more sophisticated NLP techniques

    # Create a simple model that maps job roles to skills
    job_role_to_skills = {}
    for _, row in df.iterrows():
        job_role = row['job_role']
        skills = row['skills'].split('|')
        job_role_to_skills[job_role] = skills

    # Save the mapping
    with open('ml_models/job_role_to_skills.json', 'w') as f:
        json.dump(job_role_to_skills, f, indent=2)

    print("Skill recommender trained and saved.")
    return job_role_to_skills

def train_career_transition_model(datasets):
    """Train a model to recommend career transitions"""
    print("Training career transition model...")

    # Use career transition dataset
    df = datasets['career_transition']

    # Prepare features and target
    # Features: similarity score, common skills count
    X = df[['similarity_score', 'common_skills_count']].values
    y = (df['similarity_score'] > 0.5).astype(int)  # Binary classification: good transition or not

    # Split data
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    # Train model
    model = LogisticRegression(random_state=42)
    model.fit(X_train, y_train)

    # Evaluate
    y_pred = model.predict(X_test)
    accuracy = accuracy_score(y_test, y_pred)
    print(f"Career Transition Model Accuracy: {accuracy:.4f}")

    # Save model
    joblib.dump(model, 'ml_models/career_transition_model.pkl')

    return model

def train_skill_proficiency_predictor(datasets):
    """Train a model to predict skill proficiency needed for job roles"""
    print("Training skill proficiency predictor...")

    # Use user proficiency dataset
    df = datasets['user_proficiency']

    # Prepare features and target
    # Features: all skill proficiency scores
    # Target: target job role
    skill_columns = [col for col in df.columns if col.startswith('skill_')]
    X = df[skill_columns].values
    y = df['target_job_role'].values

    # Encode job roles
    label_encoder = LabelEncoder()
    y_encoded = label_encoder.fit_transform(y)

    # Split data
    X_train, X_test, y_train, y_test = train_test_split(X, y_encoded, test_size=0.2, random_state=42)

    # Train model
    model = RandomForestClassifier(n_estimators=100, random_state=42)
    model.fit(X_train, y_train)

    # Evaluate
    y_pred = model.predict(X_test)
    accuracy = accuracy_score(y_test, y_pred)
    print(f"Skill Proficiency Predictor Accuracy: {accuracy:.4f}")

    # Save model and encoder
    joblib.dump(model, 'ml_models/skill_proficiency_model.pkl')
    joblib.dump(label_encoder, 'ml_models/proficiency_label_encoder.pkl')

    return model, label_encoder

def create_ml_directories():
    """Create directories for ML models"""
    if not os.path.exists('ml_models'):
        os.makedirs('ml_models')
        print("Created ml_models directory")

def main():
    """Main function to train all ML models"""
    print("Loading datasets...")
    datasets = load_datasets()

    print("Creating ML directories...")
    create_ml_directories()

    print("\n" + "="*50)
    print("TRAINING ML MODELS FOR CAREER ASSESSMENT SYSTEM")
    print("="*50)

    # Train job role predictor
    print("\n1. Training Job Role Predictor...")
    job_role_model, job_role_encoder = train_job_role_predictor(datasets)

    # Train skill recommender
    print("\n2. Training Skill Recommender...")
    skill_recommender = train_skill_recommender(datasets)

    # Train career transition model
    print("\n3. Training Career Transition Model...")
    transition_model = train_career_transition_model(datasets)

    # Train skill proficiency predictor
    print("\n4. Training Skill Proficiency Predictor...")
    proficiency_model, proficiency_encoder = train_skill_proficiency_predictor(datasets)

    print("\n" + "="*50)
    print("ALL MODELS TRAINED SUCCESSFULLY!")
    print("="*50)
    print("\nModels saved in 'ml_models' directory:")
    print("- job_role_predictor_model.pkl")
    print("- job_role_label_encoder.pkl")
    print("- job_role_to_skills.json")
    print("- career_transition_model.pkl")
    print("- skill_proficiency_model.pkl")
    print("- proficiency_label_encoder.pkl")

if __name__ == "__main__":
    main()