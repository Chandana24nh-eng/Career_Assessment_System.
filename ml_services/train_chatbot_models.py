"""
Chatbot ML Model Training Script
This script trains the ML models for the chatbot interview agent
"""
import sys
import os

import joblib
import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, accuracy_score
from sklearn.preprocessing import LabelEncoder
import pymongo
import nltk
from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize
import re
from datetime import datetime

# Import the existing modules (now in the same directory)
from hr_answer_scorer import HrAnswerScorer
from job_recommendation_model import JobRecommendationModel

def train_hr_answer_scorer():
    """Train the HR answer scorer model"""
    print("Training HR Answer Scorer...")

    # Initialize the HR answer scorer
    hr_scorer = HrAnswerScorer()

    # Load training data using the built-in method
    df = hr_scorer.get_sample_training_data()

    if df.empty:
        print("No training data available")
        return False

    print(f"Loaded {len(df)} training samples for HR Answer Scorer")

    # Prepare features using TF-IDF
    X = hr_scorer.vectorizer.fit_transform(df['text'])
    y = df['score']

    # Convert to numpy arrays to ensure proper operations
    y = np.array(y)

    # Split data for training and testing
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    # Train the model
    hr_scorer.model = LogisticRegression()
    hr_scorer.model.fit(X_train, y_train)

    # Evaluate the model
    y_pred = hr_scorer.model.predict(X_test)
    y_test = np.array(y_test)  # Ensure y_test is numpy array
    y_pred = np.array(y_pred)  # Ensure y_pred is numpy array
    mse = ((y_test - y_pred) ** 2).mean()
    # Calculate R² manually to avoid the error - using numpy mean
    ss_res = sum((y_test - y_pred) ** 2)
    ss_tot = sum((y_test - np.mean(y_test)) ** 2)
    r2 = 1 - (ss_res / ss_tot)

    print(f"HR Answer Scorer - MSE: {mse:.2f}, R²: {r2:.2f}")

    hr_scorer.is_trained = True

    # Create ml_models directory if it doesn't exist
    os.makedirs('ml_models', exist_ok=True)

    # Save the model
    hr_scorer.save_model()

    return True

def train_job_recommendation_model():
    """Train the job recommendation model"""
    print("\nTraining Job Recommendation Model...")

    # Initialize the job recommendation model
    job_recommender = JobRecommendationModel()

    # Load training data using the built-in method
    df = job_recommender.get_sample_training_data()

    if df.empty:
        print("No training data available")
        return False

    print(f"Loaded {len(df)} training samples for Job Recommendation Model")

    # Prepare features
    X, y, feature_cols = job_recommender.prepare_features(df)

    # Encode the target labels
    y_encoded = job_recommender.label_encoder.fit_transform(y)

    # Split data for training and testing
    X_train, X_test, y_train, y_test = train_test_split(X, y_encoded, test_size=0.2, random_state=42)

    # Train the model
    job_recommender.model = RandomForestClassifier(n_estimators=100, random_state=42)
    job_recommender.model.fit(X_train, y_train)

    # Evaluate the model
    y_pred = job_recommender.model.predict(X_test)
    accuracy = accuracy_score(y_test, y_pred)

    print(f"Job Recommendation Model - Accuracy: {accuracy:.2f}")

    job_recommender.is_trained = True
    job_recommender.feature_cols = feature_cols  # Store feature columns

    # Create ml_models directory if it doesn't exist
    os.makedirs('ml_models', exist_ok=True)

    # Save the model
    job_recommender.save_model()

    return True

def main():
    print("Starting Chatbot ML Model Training...")

    # Train the models
    hr_success = train_hr_answer_scorer()
    job_success = train_job_recommendation_model()

    if hr_success and job_success:
        print("\nAll models trained successfully!")
        print("Models saved in ml_models/ directory")
    else:
        print("\nSome models failed to train.")

    print("\nTraining completed.")

if __name__ == "__main__":
    main()