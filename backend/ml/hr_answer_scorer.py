"""
HR Answer Scoring Model
This module handles scoring of HR/scenario answers using rule-based and ML techniques
"""
import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_squared_error, r2_score
import joblib
import re
import nltk
from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize
import pymongo
import os
from datetime import datetime
import json

class HrAnswerScorer:
    def __init__(self):
        self.vectorizer = TfidfVectorizer(max_features=5000, stop_words='english')
        self.model = LinearRegression()
        self.is_trained = False
        self.mongo_client = None
        self.db = None

        # Initialize NLTK resources
       # Initialize NLTK resources
    try:
        nltk.download('punkt', quiet=True)
        nltk.download('punkt_tab', quiet=True)
        nltk.download('stopwords', quiet=True)
    except Exception as e:
        print(f"NLTK resource download warning: {e}")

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

    def preprocess_text(self, text):
        """Clean and preprocess text for ML model"""
        if not text:
            return ""

        # Convert to lowercase
        text = text.lower()

        # Remove special characters and digits
        text = re.sub(r'[^a-zA-Z\s]', '', text)

        # Tokenize and remove stopwords
        try:
            stop_words = set(stopwords.words('english'))
            word_tokens = word_tokenize(text)
            filtered_text = [w for w in word_tokens if w not in stop_words]
            return ' '.join(filtered_text)
        except:
            # Fallback if NLTK fails
            return text

    def evaluate_communication(self, answer_text):
        """Evaluate communication skills (High weight)"""
        if not answer_text:
            return 0

        score = 0

        # Check for clarity and structure
        words = answer_text.split()
        if len(words) >= 50:  # Adequate length for meaningful answer
            score += 1
        if len(words) >= 100:  # Good length
            score += 1
        if len(words) >= 150:  # Excellent length
            score += 1

        # Check for rambling (too many words without clear structure)
        if len(words) > 300:
            score -= 1  # Penalize for rambling

        # Check for coherent structure
        sentences = re.split(r'[.!?]+', answer_text)
        meaningful_sentences = [s.strip() for s in sentences if len(s.strip()) > 10]
        if len(meaningful_sentences) >= 2:
            score += 1
        if len(meaningful_sentences) >= 3:
            score += 1

        # Normalize to 0-5 scale
        score = max(0, min(5, score))
        return score

    def evaluate_attitude(self, answer_text):
        """Evaluate attitude (Very High weight)"""
        if not answer_text:
            return 0

        score = 0

        # Positive attitude indicators
        positive_indicators = [
            'learn', 'grow', 'improve', 'develop', 'challenge', 'opportunity',
            'excited', 'passionate', 'enthusiastic', 'motivated', 'driven',
            'proactive', 'initiative', 'responsible', 'accountable', 'proud',
            'accomplished', 'achieved', 'strived', 'struggled', 'persevered',
            'career goals', 'professional development', 'growth mindset'
        ]

        # Negative attitude indicators
        negative_indicators = [
            'don\'t know', 'not sure', 'maybe', 'depends', 'whatever',
            'boring', 'tired', 'hate', 'annoying', 'difficult', 'hard',
            'quit', 'give up', 'can\'t', 'won\'t', 'impossible'
        ]

        answer_lower = answer_text.lower()

        # Count positive indicators
        positive_count = sum(1 for indicator in positive_indicators if indicator in answer_lower)
        score += min(3, positive_count)  # Max 3 points for positive attitude

        # Count negative indicators
        negative_count = sum(1 for indicator in negative_indicators if indicator in answer_lower)
        score -= min(2, negative_count)  # Max 2 points deduction for negative attitude

        # Normalize to 0-3 scale (with possible negative)
        score = max(0, min(3, score))
        return score

    def evaluate_honesty(self, answer_text):
        """Evaluate honesty (Very High weight)"""
        if not answer_text:
            return 0

        score = 0

        # Check for fake weaknesses (e.g., "I work too hard")
        fake_weaknesses = [
            'work too hard', 'perfectionist', 'overthink', 'overwork',
            'too dedicated', 'overfocus', 'too much of a perfectionist',
            'workaholic', 'too detail-oriented', 'too much of a perfectionist'
        ]

        answer_lower = answer_text.lower()

        # Check for specific, realistic weaknesses
        realistic_weaknesses = [
            'time management', 'public speaking', 'delegation', 'asking for help',
            'procrastination', 'impatience', 'detail oriented', 'multitasking',
            'presenting', 'networking', 'leading', 'negotiating', 'prioritizing'
        ]

        # Penalize for fake weaknesses
        for fake in fake_weaknesses:
            if fake in answer_lower:
                score -= 3  # Significant penalty for fake weaknesses

        # Reward for realistic weaknesses with improvement plans
        for realistic in realistic_weaknesses:
            if realistic in answer_lower:
                score += 1
                # Additional points if they mention improvement
                if any(phrase in answer_lower for phrase in ['working on', 'improving', 'trying to', 'developing', 'learning to', 'addressing']):
                    score += 2

        # Normalize to -3 to 3 scale (can be negative for dishonest answers)
        score = max(-3, min(3, score))
        return score

    def evaluate_confidence(self, answer_text):
        """Evaluate confidence (not arrogance) (High weight)"""
        if not answer_text:
            return 0

        score = 0

        # Confidence indicators
        confident_indicators = [
            'I believe', 'I know', 'I can', 'I have', 'I did', 'I will',
            'my experience', 'my skills', 'my ability', 'I\'m confident',
            'I\'m capable', 'I understand', 'I feel prepared', 'I\'m ready'
        ]

        # Arrogance indicators
        arrogance_indicators = [
            'I\'m the best', 'I\'m better than', 'everyone else', 'nobody else',
            'I always', 'I never', 'nobody understands', 'I know everything',
            'no one', 'only I', 'superior', 'above others', 'better than anyone'
        ]

        answer_lower = answer_text.lower()

        # Count confident indicators
        confident_count = sum(1 for indicator in confident_indicators if indicator.lower() in answer_lower)
        score += min(2, confident_count)  # Max 2 points for confidence

        # Count arrogance indicators
        arrogance_count = sum(1 for indicator in arrogance_indicators if indicator.lower() in answer_lower)
        score -= min(2, arrogance_count)  # Max 2 points deduction for arrogance

        # Check for balanced response (shows self-awareness)
        balanced_indicators = [
            'I think', 'I feel', 'sometimes', 'occasionally', 'I try',
            'I\'m working on', 'I\'m learning', 'I\'m developing', 'I aim to',
            'I would like to', 'I hope to', 'I plan to'
        ]

        balanced_count = sum(1 for indicator in balanced_indicators if indicator.lower() in answer_lower)
        score += min(1, balanced_count)  # Max 1 point for balanced response

        # Normalize to 0-3 scale
        score = max(0, min(3, score))
        return score

    def evaluate_cultural_fit(self, answer_text):
        """Evaluate cultural fit (Medium weight)"""
        if not answer_text:
            return 0

        score = 0

        # Cultural fit indicators
        cultural_indicators = [
            'team', 'collaboration', 'cooperation', 'together', 'support',
            'help', 'learn from others', 'share', 'communicate', 'feedback',
            'company values', 'corporate culture', 'teamwork', 'synergy',
            'inclusive', 'diverse', 'growing together', 'shared goals'
        ]

        answer_lower = answer_text.lower()

        # Count cultural fit indicators
        cultural_count = sum(1 for indicator in cultural_indicators if indicator in answer_lower)
        score += min(2, cultural_count)  # Max 2 points

        # Normalize to 0-2 scale
        score = max(0, min(2, score))
        return score

    def evaluate_voice_hr_answer(self, answer_data, question_data=None):
        """Evaluate HR answer with voice-specific metrics"""
        # Extract text and voice metrics
        text_answer = answer_data.get('transcript', answer_data.get('text', ''))
        clarity_score = answer_data.get('clarity_score', 0.5)
        confidence_score = answer_data.get('confidence_score', 0.5)
        pause_count = answer_data.get('pause_count', 0)
        speech_rate = answer_data.get('speech_rate', None)
        question_text = question_data.get('question', '') if question_data else ''

        # Evaluate the text content using existing methods
        communication_score = self.evaluate_communication(text_answer)
        attitude_score = self.evaluate_attitude(text_answer)
        honesty_score = self.evaluate_honesty(text_answer)
        confidence_text_score = self.evaluate_confidence(text_answer)
        cultural_fit_score = self.evaluate_cultural_fit(text_answer)

        # Calculate base score based on text content
        total_weight = 3 + 4 + 4 + 3 + 2  # 16
        base_score = (
            communication_score * 3 +
            attitude_score * 4 +
            honesty_score * 4 +
            confidence_text_score * 3 +
            cultural_fit_score * 2
        ) / total_weight

        # Apply voice-specific adjustments
        voice_adjustment = 0.0

        # Adjust based on clarity score (0.0 to 1.0)
        voice_adjustment += (clarity_score - 0.5) * 2  # Range: -1 to +1

        # Adjust based on confidence score (0.0 to 1.0)
        voice_adjustment += (confidence_score - 0.5) * 2  # Range: -1 to +1

        # Adjust based on pause count (penalize for excessive pauses)
        if pause_count > 5:
            voice_adjustment -= 1.0
        elif pause_count > 2:
            voice_adjustment -= 0.5

        # Calculate final score with voice adjustments
        final_score = base_score + voice_adjustment
        final_score = max(0, min(3.25, final_score))  # Keep within reasonable range

        # Convert to 0-10 scale
        final_score_scaled = (final_score / 3.25) * 10
        final_score_scaled = max(0, min(10, final_score_scaled))

        # Determine pass/fail/hold status
        if final_score_scaled >= 7:
            status = "PASS"
            feedback = "Clear, honest, and motivated response with good voice delivery"
        elif final_score_scaled >= 4:
            status = "HOLD"
            feedback = "Good skills but weak attitude or unclear response or voice delivery issues"
        else:
            status = "REJECT"
            feedback = "Excuses, fake answers, no clarity, or poor voice delivery"

        # Determine label based on score
        if final_score_scaled >= 7:
            label = "Good"
        elif final_score_scaled >= 5:
            label = "Average"
        else:
            label = "Poor"

        # Generate detailed feedback
        feedback_parts = []
        if pause_count > 3:
            feedback_parts.append(f"Note: {pause_count} pauses detected. Work on speaking more fluidly.")
        if clarity_score < 0.6:
            feedback_parts.append("Work on speaking more clearly.")
        if confidence_score < 0.6:
            feedback_parts.append("Try to project more confidence in your voice.")
        if feedback_parts:
            feedback += " " + " ".join(feedback_parts)

        return {
            "score": float(final_score_scaled),
            "label": label,
            "status": status,
            "feedback": feedback,
            "breakdown": {
                "communication": communication_score,
                "attitude": attitude_score,
                "honesty": honesty_score,
                "confidence": confidence_text_score,
                "cultural_fit": cultural_fit_score,
                "voice_clarity": clarity_score,
                "voice_confidence": confidence_score,
                "pause_count": pause_count
            }
        }

    def evaluate_hr_answer(self, question_id, answer_text):
        """Evaluate HR answer based on proper criteria"""
        # Get question topic to apply specific evaluation if needed
        # For now, we'll use general evaluation

        communication_score = self.evaluate_communication(answer_text)
        attitude_score = self.evaluate_attitude(answer_text)
        honesty_score = self.evaluate_honesty(answer_text)
        confidence_score = self.evaluate_confidence(answer_text)
        cultural_fit_score = self.evaluate_cultural_fit(answer_text)

        # Apply weights as specified
        # Communication: High (weight 3)
        # Attitude: Very High (weight 4)
        # Honesty: Very High (weight 4)
        # Confidence: High (weight 3)
        # Cultural fit: Medium (weight 2)

        total_weight = 3 + 4 + 4 + 3 + 2  # 16
        weighted_score = (
            communication_score * 3 +
            attitude_score * 4 +
            honesty_score * 4 +
            confidence_score * 3 +
            cultural_fit_score * 2
        ) / total_weight

        # Convert to 0-10 scale
        # Normalize based on max possible score (max would be 5*3 + 3*4 + 3*4 + 3*3 + 2*2 = 15 + 12 + 12 + 9 + 4 = 52 / 16 = 3.25)
        final_score = (weighted_score / 3.25) * 10  # Scale to 0-10 range
        final_score = max(0, min(10, final_score))

        # Determine pass/fail/hold status
        if final_score >= 7:
            status = "PASS"
            feedback = "Clear, honest, and motivated response"
        elif final_score >= 4:
            status = "HOLD"
            feedback = "Good skills but weak attitude or unclear response"
        else:
            status = "REJECT"
            feedback = "Excuses, fake answers, or no clarity"

        # Determine label based on score
        if final_score >= 7:
            label = "Good"
        elif final_score >= 5:
            label = "Average"
        else:
            label = "Poor"

        return {
            "score": float(final_score),
            "label": label,
            "status": status,
            "feedback": feedback,
            "breakdown": {
                "communication": communication_score,
                "attitude": attitude_score,
                "honesty": honesty_score,
                "confidence": confidence_score,
                "cultural_fit": cultural_fit_score
            }
        }

    def create_sample_dataset(self):
        """Create a sample dataset for HR answers (for demonstration)"""
        sample_data = [
            {
                "questionId": "HR_INTRO_001",
                "answerText": "I am a software engineer with 5 years of experience in web development. I've worked on several projects involving React and Node.js. I'm passionate about creating user-friendly applications and constantly learning new technologies.",
                "score": 8,
                "label": "Good",
                "difficulty": "Medium"
            },
            {
                "questionId": "HR_MOTIVATION_001",
                "answerText": "I chose this role because it aligns with my career goals in full-stack development. I want to work on challenging projects that allow me to grow my skills while contributing to meaningful products.",
                "score": 9,
                "label": "Good",
                "difficulty": "Medium"
            },
            {
                "questionId": "HR_STRENGTHS_002",
                "answerText": "I sometimes struggle with time management, but I'm actively working on it by using project management tools and setting daily priorities.",
                "score": 7,
                "label": "Good",
                "difficulty": "Medium"
            },
            {
                "questionId": "HR_BEHAVIOR_001",
                "answerText": "I don't know how to handle conflicts. I usually just avoid them.",
                "score": 2,
                "label": "Poor",
                "difficulty": "Easy"
            }
        ]

        # Connect to MongoDB and insert sample data
        try:
            if self.db is not None:
                collection = self.db['hr_answers_ml']
                collection.insert_many(sample_data)
                print(f"Inserted {len(sample_data)} sample records into hr_answers_ml collection")
        except:
            # If MongoDB is not available, just continue without storing
            pass

    def load_training_data(self):
        """Load training data from MongoDB"""
        # Check if db is None before using it
        if self.db is None:
            self.connect_to_mongodb()

        try:
            if self.db is not None:
                collection = self.db['hr_answers_ml']
                documents = list(collection.find({}, {'answerText': 1, 'score': 1, 'label': 1}))

                if not documents:
                    print("No training data found in MongoDB, creating sample dataset...")
                    self.create_sample_dataset()
                    documents = list(collection.find({}, {'answerText': 1, 'score': 1, 'label': 1}))

                texts = []
                scores = []
                labels = []

                for doc in documents:
                    texts.append(self.preprocess_text(doc.get('answerText', '')))
                    scores.append(doc.get('score', 0))
                    labels.append(doc.get('label', 'Unknown'))

                return pd.DataFrame({
                    'text': texts,
                    'score': scores,
                    'label': labels
                })
        except Exception as e:
            print(f"Error loading training data: {e}")

        # If MongoDB fails, return sample data for demo
        return self.get_sample_training_data()

    def get_sample_training_data(self):
        """Return sample data for demonstration"""
        sample_data = {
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
        return pd.DataFrame(sample_data)

    def train_model(self):
        """Train the HR answer scoring model"""
        print("Loading training data...")
        df = self.load_training_data()

        if df.empty:
            raise ValueError("No training data available")

        print(f"Loaded {len(df)} training samples")

        # Prepare features
        X = self.vectorizer.fit_transform(df['text'])
        y = df['score']

        # Split data for training and testing
        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

        # Train the model (Linear Regression as baseline)
        self.model = LinearRegression()
        self.model.fit(X_train, y_train)

        # Evaluate the model
        y_pred = self.model.predict(X_test)
        mse = mean_squared_error(y_test, y_pred)
        r2 = r2_score(y_test, y_pred)

        print(f"Model trained - MSE: {mse:.2f}, R²: {r2:.2f}")

        self.is_trained = True

        # Save the model
        self.save_model()

    def save_model(self):
        """Save the trained model to disk"""
        try:
            joblib.dump(self.model, 'ml_models/hr_answer_model.pkl')
            joblib.dump(self.vectorizer, 'ml_models/hr_answer_vectorizer.pkl')
            print("Model saved successfully")
        except Exception as e:
            print(f"Error saving model: {e}")

    def load_model(self):
        """Load a pre-trained model from disk"""
        try:
            self.model = joblib.load('ml_models/hr_answer_model.pkl')
            self.vectorizer = joblib.load('ml_models/hr_answer_vectorizer.pkl')
            self.is_trained = True
            print("Model loaded successfully")
            return True
        except Exception as e:
            print(f"Error loading model: {e}")
            return False

    def predict_score(self, answer_text):
        """Predict score for an HR answer using both rule-based and ML approaches"""
        # Use our rule-based evaluation as primary
        return self.evaluate_hr_answer(None, answer_text)

    def predict_voice_score(self, answer_data, question_data=None):
        """Predict score for a voice HR answer with voice metrics"""
        # Use our enhanced voice evaluation
        return self.evaluate_voice_hr_answer(answer_data, question_data)

    def predict_batch(self, answer_texts):
        """Predict scores for multiple answers"""
        results = []

        for text in answer_texts:
            result = self.predict_score(text)
            results.append(result)

        return results

# Initialize the scorer
hr_scorer = HrAnswerScorer()