import json
import os
import random
from collections import defaultdict
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import nltk
from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize
import re

# Download required NLTK data
try:
    nltk.data.find('tokenizers/punkt')
except LookupError:
    nltk.download('punkt')

try:
    nltk.data.find('corpora/stopwords')
except LookupError:
    nltk.download('stopwords')

# Define paths
DATA_DIR = r"c:\Users\raksh\Career_Assessment_System\career_assessment_system\data"
FINAL_DATASETS_DIR = os.path.join(DATA_DIR, "final_datasets")
SKILL_DATASETS_DIR = os.path.join(FINAL_DATASETS_DIR, "skill_datasets")
ML_MODELS_DIR = os.path.join(DATA_DIR, "ml_models")

class QuestionGenerator:
    def __init__(self):
        self.stop_words = set(stopwords.words('english'))
        self.vectorizer = TfidfVectorizer(max_features=1000, stop_words='english')
        self.skill_questions = {}
        self.skill_vectors = {}

    def load_skill_datasets(self):
        """Load all skill datasets for training"""
        print("Loading skill datasets...")
        skill_files = [f for f in os.listdir(SKILL_DATASETS_DIR) if f.endswith('.json')]

        for filename in skill_files[:50]:  # Limit to first 50 for demo
            try:
                filepath = os.path.join(SKILL_DATASETS_DIR, filename)
                with open(filepath, 'r', encoding='utf-8') as f:
                    data = json.load(f)

                skill_name = data["skill_name"]
                questions = []

                # Extract MCQ questions
                for difficulty in data["questions"]["mcq"]:
                    for q in data["questions"]["mcq"][difficulty]:
                        questions.append(q["question"])

                # Extract open-ended questions
                for q in data["questions"]["open_ended"]:
                    questions.append(q["question"])

                self.skill_questions[skill_name] = questions
                print(f"Loaded {len(questions)} questions for {skill_name}")

            except Exception as e:
                print(f"Error loading {filename}: {e}")

        print(f"Loaded datasets for {len(self.skill_questions)} skills")

    def preprocess_text(self, text):
        """Preprocess text for analysis"""
        # Convert to lowercase
        text = text.lower()

        # Remove special characters and digits
        text = re.sub(r'[^a-zA-Z\s]', '', text)

        # Tokenize
        tokens = word_tokenize(text)

        # Remove stopwords
        tokens = [token for token in tokens if token not in self.stop_words]

        return ' '.join(tokens)

    def extract_key_terms(self, questions):
        """Extract key terms from questions"""
        processed_questions = [self.preprocess_text(q) for q in questions]

        # Fit vectorizer
        tfidf_matrix = self.vectorizer.fit_transform(processed_questions)

        # Get feature names (terms)
        feature_names = self.vectorizer.get_feature_names_out()

        # Calculate average TF-IDF scores
        mean_scores = np.mean(tfidf_matrix.toarray(), axis=0)

        # Get top terms
        term_scores = list(zip(feature_names, mean_scores))
        term_scores.sort(key=lambda x: x[1], reverse=True)

        return [term for term, score in term_scores[:20]]  # Top 20 terms

    def generate_question_templates(self, skill_name):
        """Generate question templates based on existing questions"""
        if skill_name not in self.skill_questions:
            return []

        questions = self.skill_questions[skill_name]
        key_terms = self.extract_key_terms(questions)

        # Common question patterns
        patterns = [
            "What are the advantages and disadvantages of using {}?",
            "How would you implement {} in a real-world scenario?",
            "Explain the concept of {} and provide an example.",
            "When would you choose {} over alternative approaches?",
            "What is the purpose of {} in this context?",
            "Describe a situation where {} would be beneficial.",
            "Compare and contrast {} with related concepts.",
            "Explain how {} fits into a larger system architecture.",
            "What are the performance considerations for {}?",
            "How would you troubleshoot issues with {}?"
        ]

        # Generate templates using key terms
        templates = []
        for pattern in patterns:
            for term in key_terms[:5]:  # Use top 5 terms
                templates.append(pattern.format(term))

        return templates

    def generate_similar_questions(self, base_question, count=5):
        """Generate similar questions based on a base question"""
        # Simple template-based approach
        variations = [
            "Can you explain {} in more detail?",
            "What are the key aspects of {}?",
            "How does {} work in practice?",
            "What challenges might arise with {}?",
            "Why is {} important in this field?"
        ]

        # Extract main concept from question
        words = base_question.split()
        if len(words) > 3:
            concept = ' '.join(words[3:6])  # Take a few words as concept
        else:
            concept = base_question[:20]  # Take first 20 chars

        questions = []
        for variation in variations[:count]:
            questions.append(variation.format(concept))

        return questions

    def train_model(self):
        """Train the question generation model"""
        print("Training question generation model...")

        # Load skill datasets
        self.load_skill_datasets()

        # For each skill, extract key terms and generate templates
        self.skill_templates = {}
        for skill_name in self.skill_questions:
            templates = self.generate_question_templates(skill_name)
            self.skill_templates[skill_name] = templates
            print(f"Generated {len(templates)} templates for {skill_name}")

        print("Model training completed!")

    def generate_questions(self, skill_name, count=10):
        """Generate new questions for a specific skill"""
        if skill_name not in self.skill_templates:
            print(f"No templates found for {skill_name}")
            return []

        templates = self.skill_templates[skill_name]
        if not templates:
            print(f"No templates available for {skill_name}")
            return []

        # Generate questions by sampling templates
        generated_questions = []
        for i in range(count):
            template = random.choice(templates)
            generated_questions.append({
                "id": f"gen-{skill_name.lower().replace(' ', '_')}-{i+1}",
                "question": template,
                "source": "ml_generated"
            })

        return generated_questions

    def save_model(self):
        """Save the trained model components"""
        model_data = {
            "skill_templates": self.skill_templates,
            "skill_questions": {k: v[:10] for k, v in self.skill_questions.items()}  # Save sample questions
        }

        model_file = os.path.join(ML_MODELS_DIR, "question_generation_model.json")
        with open(model_file, 'w', encoding='utf-8') as f:
            json.dump(model_data, f, indent=2, ensure_ascii=False)

        print(f"Model saved to {model_file}")

def main():
    """Main function to train the question generation model"""
    print("Starting ML question generation model training...")

    # Create ML models directory if it doesn't exist
    os.makedirs(ML_MODELS_DIR, exist_ok=True)

    # Initialize question generator
    generator = QuestionGenerator()

    # Train the model
    generator.train_model()

    # Save the model
    generator.save_model()

    # Test question generation
    print("\nTesting question generation...")
    test_skills = list(generator.skill_templates.keys())[:3]  # Test with first 3 skills

    for skill in test_skills:
        print(f"\nGenerating questions for {skill}:")
        questions = generator.generate_questions(skill, 5)
        for q in questions:
            print(f"  - {q['question']}")

    print("\nML question generation model training completed!")

if __name__ == "__main__":
    main()