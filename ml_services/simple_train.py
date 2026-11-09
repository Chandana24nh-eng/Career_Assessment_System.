"""
Simple Chatbot ML Model Training Script
"""
import os
import sys
import joblib
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score
from sklearn.preprocessing import LabelEncoder
from sklearn.feature_extraction.text import TfidfVectorizer

# Print statements to see progress
print("Starting Simple Training...")

# Create sample data for HR answers
hr_data = {
    'text': [
        "I am a software engineer with 5 years of experience in web development. I've worked on several projects involving React and Node.js. I'm passionate about creating user-friendly applications and constantly learning new technologies.",
        "I chose this role because it aligns with my career goals in full-stack development. I want to work on challenging projects that allow me to grow my skills while contributing to meaningful products.",
        "I don't know how to handle conflicts. I usually just avoid them.",
        "When faced with a challenging situation, I employ a systematic approach. First, I analyze the problem thoroughly, then I gather input from all stakeholders involved. After careful consideration, I develop an action plan that addresses the core issues while maintaining positive relationships.",
        "It depends. Sometimes I talk to them, sometimes I ignore it.",
        "I take initiative to address problems directly while maintaining respect for all parties involved.",
        "I follow company protocols and let management handle conflicts.",
        "I try to understand different viewpoints before proposing solutions that work for everyone."
    ],
    'score': [8, 9, 2, 9, 4, 8, 5, 7],
    'label': ['Good', 'Good', 'Poor', 'Good', 'Poor', 'Good', 'Average', 'Good']
}

hr_df = pd.DataFrame(hr_data)
print(f"Created HR training data with {len(hr_df)} samples")

# Create a simple model for HR answer scoring
vectorizer = TfidfVectorizer(max_features=1000, stop_words='english')
X = vectorizer.fit_transform(hr_df['text'])
y = hr_df['score']

# Split data
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
print(f"Split data - Training: {X_train.shape[0]}, Testing: {X_test.shape[0]}")

# Train model
hr_model = LogisticRegression()
hr_model.fit(X_train, y_train)
print("HR Answer Scorer model trained")

# Create sample data for job recommendations
job_data = {
    'skills': [
        'Python,JavaScript,SQL',
        'Java,Spring,SQL,Hibernate',
        'Python,Machine Learning,Statistics,Data Visualization',
        'Leadership,Communication,Risk Management,Agile',
        'UI Design,User Research,Prototyping,Figma',
        'Python,Django,JavaScript,React'
    ],
    'technicalScore': [85, 90, 88, 60, 75, 80],
    'hrScore': [75, 80, 70, 90, 80, 70],
    'jobRole': [
        'Software Engineer', 'Backend Developer', 'Data Scientist',
        'Project Manager', 'UX Designer', 'Full Stack Developer'
    ]
}

job_df = pd.DataFrame(job_data)
print(f"Created job recommendation data with {len(job_df)} samples")

# Create features for job recommendation
all_skills = set()
for skills_str in job_df['skills']:
    skills = skills_str.split(',')
    all_skills.update(skills)

# Create binary features for each skill
for skill in all_skills:
    skill_clean = f'skill_{skill.replace(" ", "_").replace("-", "_")}'
    job_df[skill_clean] = job_df['skills'].apply(
        lambda x: 1 if skill in x else 0
    )

# Prepare features
feature_cols = ['technicalScore', 'hrScore'] + [col for col in job_df.columns if col.startswith('skill_')]
X_job = job_df[feature_cols]
y_job = job_df['jobRole']

# Encode labels
label_encoder = LabelEncoder()
y_job_encoded = label_encoder.fit_transform(y_job)

# Split data
X_train_job, X_test_job, y_train_job, y_test_job = train_test_split(X_job, y_job_encoded, test_size=0.2, random_state=42)
print(f"Job model split - Training: {X_train_job.shape[0]}, Testing: {X_test_job.shape[0]}")

# Train job recommendation model
job_model = RandomForestClassifier(n_estimators=50, random_state=42)
job_model.fit(X_train_job, y_train_job)
print("Job Recommendation model trained")

# Create ml_models directory
os.makedirs('ml_models', exist_ok=True)
print("Created ml_models directory")

# Save models
joblib.dump(hr_model, 'ml_models/hr_answer_model.pkl')
joblib.dump(vectorizer, 'ml_models/hr_answer_vectorizer.pkl')
joblib.dump(job_model, 'ml_models/job_recommendation_model.pkl')
joblib.dump(label_encoder, 'ml_models/job_recommendation_label_encoder.pkl')

print("All models saved successfully!")
print("Training completed.")