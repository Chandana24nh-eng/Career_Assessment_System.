"""
Job Role Recommendation Model
This module recommends job roles based on skills and assessment scores
"""
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
from sklearn.metrics import classification_report, accuracy_score
import joblib
import pymongo
import os
from datetime import datetime

class JobRecommendationModel:
    def __init__(self):
        self.model = RandomForestClassifier(n_estimators=100, random_state=42)
        self.label_encoder = LabelEncoder()
        self.is_trained = False
        self.mongo_client = None
        self.db = None
        self.skill_encoder = None

    def connect_to_mongodb(self):
        """Connect to MongoDB for dataset storage"""
        try:
            # Use MongoDB connection string from environment or default
            mongo_uri = os.getenv('MONGODB_URI', 'mongodb://localhost:27017/')
            self.mongo_client = pymongo.MongoClient(mongo_uri)
            self.db = self.mongo_client['career_assessment']
            return True
        except Exception as e:
            print(f"Failed to connect to MongoDB: {e}")
            return False

    def create_sample_dataset(self):
        """Create a sample dataset for job recommendations (for demonstration)"""
        sample_data = [
            {
                "skills": ["Python", "JavaScript", "SQL"],
                "technicalScore": 85,
                "hrScore": 75,
                "jobRole": "Software Engineer",
                "experienceLevel": "Junior"
            },
            {
                "skills": ["Java", "Spring", "SQL", "Hibernate"],
                "technicalScore": 90,
                "hrScore": 80,
                "jobRole": "Backend Developer",
                "experienceLevel": "Mid"
            },
            {
                "skills": ["Python", "Machine Learning", "Statistics", "Data Visualization"],
                "technicalScore": 88,
                "hrScore": 70,
                "jobRole": "Data Scientist",
                "experienceLevel": "Mid"
            },
            {
                "skills": ["Leadership", "Communication", "Risk Management", "Agile"],
                "technicalScore": 60,
                "hrScore": 90,
                "jobRole": "Project Manager",
                "experienceLevel": "Senior"
            },
            {
                "skills": ["UI Design", "User Research", "Prototyping", "Figma"],
                "technicalScore": 75,
                "hrScore": 80,
                "jobRole": "UX Designer",
                "experienceLevel": "Mid"
            },
            {
                "skills": ["Python", "Django", "JavaScript", "React"],
                "technicalScore": 80,
                "hrScore": 70,
                "jobRole": "Full Stack Developer",
                "experienceLevel": "Mid"
            }
        ]

        # Connect to MongoDB and insert sample data
        if self.connect_to_mongodb():
            collection = self.db['job_skill_training']
            collection.insert_many(sample_data)
            print(f"Inserted {len(sample_data)} sample records into job_skill_training collection")

    def load_training_data(self):
        """Load training data from MongoDB"""
        if not self.db:
            self.connect_to_mongodb()

        if not self.db:
            # If MongoDB connection fails, return sample data for demo
            return self.get_sample_training_data()

        try:
            collection = self.db['job_skill_training']
            documents = list(collection.find({}, {
                'skills': 1,
                'technicalScore': 1,
                'hrScore': 1,
                'jobRole': 1,
                'experienceLevel': 1
            }))

            if not documents:
                print("No training data found in MongoDB, creating sample dataset...")
                self.create_sample_dataset()
                documents = list(collection.find({}, {
                    'skills': 1,
                    'technicalScore': 1,
                    'hrScore': 1,
                    'jobRole': 1,
                    'experienceLevel': 1
                }))

            # Process the data
            skills_list = []
            technical_scores = []
            hr_scores = []
            job_roles = []
            experience_levels = []

            for doc in documents:
                skills = doc.get('skills', [])
                # Create a skill vector representation
                skills_str = ','.join(sorted(skills))
                skills_list.append(skills_str)
                technical_scores.append(doc.get('technicalScore', 0))
                hr_scores.append(doc.get('hrScore', 0))
                job_roles.append(doc.get('jobRole', 'Unknown'))
                experience_levels.append(doc.get('experienceLevel', 'Unknown'))

            return pd.DataFrame({
                'skills': skills_list,
                'technicalScore': technical_scores,
                'hrScore': hr_scores,
                'jobRole': job_roles,
                'experienceLevel': experience_levels
            })
        except Exception as e:
            print(f"Error loading training data: {e}")
            return self.get_sample_training_data()

    def get_sample_training_data(self):
        """Return sample training data for demonstration"""
        sample_data = {
            'skills': [
                'Python,JavaScript,SQL',
                'Java,Spring,SQL,Hibernate',
                'Python,Machine Learning,Statistics,Data Visualization',
                'Leadership,Communication,Risk Management,Agile',
                'UI Design,User Research,Prototyping,Figma',
                'Python,Django,JavaScript,React',
                'C++,Algorithms,System Design',
                'Communication,Leadership,Project Management',
                'React,Node.js,JavaScript,HTML,CSS',
                'Python,Data Analysis,Pandas,NumPy'
            ],
            'technicalScore': [85, 90, 88, 60, 75, 80, 92, 70, 82, 78],
            'hrScore': [75, 80, 70, 90, 80, 70, 65, 85, 75, 70],
            'jobRole': [
                'Software Engineer', 'Backend Developer', 'Data Scientist',
                'Project Manager', 'UX Designer', 'Full Stack Developer',
                'Systems Engineer', 'Team Lead', 'Frontend Developer', 'Data Analyst'
            ],
            'experienceLevel': ['Junior', 'Mid', 'Mid', 'Senior', 'Mid', 'Mid', 'Senior', 'Mid', 'Mid', 'Junior']
        }
        return pd.DataFrame(sample_data)

    def prepare_features(self, df):
        """Prepare features for training"""
        # Create features from skills (one-hot encoding approach for simplicity)
        all_skills = set()
        for skills_str in df['skills']:
            skills = skills_str.split(',')
            all_skills.update(skills)

        # Create binary features for each skill
        for skill in all_skills:
            df[f'skill_{skill.replace(" ", "_").replace("-", "_")}'] = df['skills'].apply(
                lambda x: 1 if skill in x else 0
            )

        # Select features for training
        feature_cols = ['technicalScore', 'hrScore'] + [col for col in df.columns if col.startswith('skill_')]
        X = df[feature_cols]
        y = df['jobRole']

        return X, y, feature_cols

    def train_model(self):
        """Train the job recommendation model"""
        print("Loading training data...")
        df = self.load_training_data()

        if df.empty:
            raise ValueError("No training data available")

        print(f"Loaded {len(df)} training samples")

        # Prepare features
        X, y, self.feature_cols = self.prepare_features(df)

        # Encode the target labels
        y_encoded = self.label_encoder.fit_transform(y)

        # Split data for training and testing
        X_train, X_test, y_train, y_test = train_test_split(X, y_encoded, test_size=0.2, random_state=42)

        # Train the model (Random Forest as baseline)
        self.model = RandomForestClassifier(n_estimators=100, random_state=42)
        self.model.fit(X_train, y_train)

        # Evaluate the model
        y_pred = self.model.predict(X_test)
        accuracy = accuracy_score(y_test, y_pred)

        print(f"Model trained - Accuracy: {accuracy:.2f}")

        self.is_trained = True

        # Save the model
        self.save_model()

    def save_model(self):
        """Save the trained model to disk"""
        try:
            joblib.dump(self.model, 'ml_models/job_recommendation_model.pkl')
            joblib.dump(self.label_encoder, 'ml_models/job_recommendation_label_encoder.pkl')
            print("Model saved successfully")
        except Exception as e:
            print(f"Error saving model: {e}")

    def load_model(self):
        """Load a pre-trained model from disk"""
        try:
            self.model = joblib.load('ml_models/job_recommendation_model.pkl')
            self.label_encoder = joblib.load('ml_models/job_recommendation_label_encoder.pkl')
            self.is_trained = True
            print("Model loaded successfully")
            return True
        except Exception as e:
            print(f"Error loading model: {e}")
            return False

    def predict_job_role(self, skills, technical_score, hr_score):
        """Predict job role based on skills and scores"""
        if not self.is_trained:
            if not self.load_model():
                print("Model not trained, training now...")
                self.train_model()

        if not self.is_trained:
            return "Generalist Position"  # Default if model still not available

        # Create a feature vector
        skills_str = ','.join(sorted(skills))

        # Create a temporary dataframe to get the same features as training
        temp_df = pd.DataFrame({
            'skills': [skills_str],
            'technicalScore': [technical_score],
            'hrScore': [hr_score]
        })

        # Add the same skill columns as in training
        all_feature_cols = getattr(self, 'feature_cols', [])
        for col in all_feature_cols:
            if col.startswith('skill_'):
                skill_name = col[6:].replace('_', ' ')  # Remove 'skill_' prefix and convert underscores back to spaces
                temp_df[col] = 1 if skill_name in skills_str else 0
            elif col == 'technicalScore':
                temp_df[col] = technical_score
            elif col == 'hrScore':
                temp_df[col] = hr_score
            else:
                temp_df[col] = 0  # Default value for other features

        # Select the same features as in training
        X_pred = temp_df[all_feature_cols]

        # Predict the job role
        prediction_encoded = self.model.predict(X_pred)[0]
        predicted_role = self.label_encoder.inverse_transform([prediction_encoded])[0]

        return predicted_role

    def predict_top_jobs(self, skills, technical_score, hr_score, top_n=3):
        """Predict top N job roles based on skills and scores"""
        if not self.is_trained:
            if not self.load_model():
                print("Model not trained, training now...")
                self.train_model()

        if not self.is_trained:
            return ["Generalist Position"]  # Default if model still not available

        # Get prediction probabilities
        skills_str = ','.join(sorted(skills))

        # Create a temporary dataframe to get the same features as training
        temp_df = pd.DataFrame({
            'skills': [skills_str],
            'technicalScore': [technical_score],
            'hrScore': [hr_score]
        })

        # Add the same skill columns as in training
        all_feature_cols = getattr(self, 'feature_cols', [])
        for col in all_feature_cols:
            if col.startswith('skill_'):
                skill_name = col[6:].replace('_', ' ')  # Remove 'skill_' prefix and convert underscores back to spaces
                temp_df[col] = 1 if skill_name in skills_str else 0
            elif col == 'technicalScore':
                temp_df[col] = technical_score
            elif col == 'hrScore':
                temp_df[col] = hr_score
            else:
                temp_df[col] = 0  # Default value for other features

        # Select the same features as in training
        X_pred = temp_df[all_feature_cols]

        # Get prediction probabilities
        try:
            prediction_probs = self.model.predict_proba(X_pred)[0]
            class_indices = np.argsort(prediction_probs)[::-1][:top_n]
            top_roles = [self.label_encoder.inverse_transform([idx])[0] for idx in class_indices]
            top_probs = [prediction_probs[idx] for idx in class_indices]

            return [(role, prob) for role, prob in zip(top_roles, top_probs)]
        except:
            # Fallback to single prediction if predict_proba fails
            predicted_role = self.predict_job_role(skills, technical_score, hr_score)
            return [(predicted_role, 1.0)]

# Initialize the job recommendation model
job_recommender = JobRecommendationModel()