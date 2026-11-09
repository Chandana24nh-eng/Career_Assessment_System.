import json
import os
import re
from collections import defaultdict
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import nltk
from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize, sent_tokenize
from nltk.stem import WordNetLemmatizer

# Download required NLTK data
try:
    nltk.data.find('tokenizers/punkt')
except LookupError:
    nltk.download('punkt')

try:
    nltk.data.find('corpora/stopwords')
except LookupError:
    nltk.download('stopwords')

try:
    nltk.data.find('corpora/wordnet')
except LookupError:
    nltk.download('wordnet')

# Define paths
DATA_DIR = r"c:\Users\raksh\Career_Assessment_System\career_assessment_system\data"
FINAL_DATASETS_DIR = os.path.join(DATA_DIR, "final_datasets")
SKILL_DATASETS_DIR = os.path.join(FINAL_DATASETS_DIR, "skill_datasets")
VOICE_EVALUATIONS_DIR = os.path.join(FINAL_DATASETS_DIR, "voice_evaluations")

class VoiceAnswerAnalyzer:
    def __init__(self):
        self.stop_words = set(stopwords.words('english'))
        self.lemmatizer = WordNetLemmatizer()
        self.skill_criteria = {}
        self.vectorizer = TfidfVectorizer(max_features=1000, stop_words='english')

    def load_voice_evaluation_framework(self):
        """Load the voice evaluation framework"""
        framework_file = os.path.join(VOICE_EVALUATIONS_DIR, "voice_evaluation_framework.json")
        if os.path.exists(framework_file):
            with open(framework_file, 'r', encoding='utf-8') as f:
                framework = json.load(f)
            self.evaluation_criteria = framework.get("criteria", {})
            print("Loaded voice evaluation framework")
        else:
            # Default framework
            self.evaluation_criteria = {
                "technical_accuracy": "Demonstrates correct understanding of concepts",
                "clarity": "Clear articulation of ideas",
                "depth": "Shows comprehensive knowledge",
                "practical_examples": "Provides relevant real-world examples",
                "communication": "Effective presentation skills"
            }
            print("Using default voice evaluation framework")

    def preprocess_text(self, text):
        """Preprocess text for analysis"""
        # Convert to lowercase
        text = text.lower()

        # Remove special characters and digits
        text = re.sub(r'[^a-zA-Z\s]', '', text)

        # Tokenize
        tokens = word_tokenize(text)

        # Remove stopwords and lemmatize
        tokens = [self.lemmatizer.lemmatize(token) for token in tokens if token not in self.stop_words]

        return ' '.join(tokens)



    def calculate_similarity(self, answer, expected_points):
        """Calculate similarity between answer and expected points"""
        if not answer or not expected_points:
            return 0.0

        # Preprocess texts
        processed_answer = self.preprocess_text(answer)
        processed_points = [self.preprocess_text(point) for point in expected_points]

        # Combine all texts for vectorization
        all_texts = [processed_answer] + processed_points

        # Vectorize
        try:
            tfidf_matrix = self.vectorizer.fit_transform(all_texts)

            # Calculate similarity between answer and each expected point
            similarities = []
            for i in range(1, len(all_texts)):  # Skip the answer (index 0)
                similarity = cosine_similarity(tfidf_matrix[0], tfidf_matrix[i])[0][0]
                similarities.append(similarity)

            # Return average similarity
            return np.mean(similarities) if similarities else 0.0
        except:
            return 0.0

    def analyze_technical_accuracy(self, answer, skill_name):
        """Analyze technical accuracy of the answer"""
        # This would typically involve checking for specific technical terms
        # For now, we'll use a simple keyword-based approach
        technical_terms = {
            "Python": ["function", "class", "variable", "loop", "list", "dictionary", "module", "object", "inheritance", "exception", "library", "framework"],
            "Java": ["class", "interface", "method", "object", "inheritance", "polymorphism", "exception", "thread", "collection", "annotation"],
            "JavaScript": ["function", "object", "array", "closure", "prototype", "async", "promise", "callback", "event", "dom"],
            "Database": ["query", "table", "index", "join", "transaction", "normalization", "primary key", "foreign key", "sql", "nosql", "acid"],
            "Networking": ["protocol", "ip", "router", "firewall", "bandwidth", "latency", "tcp", "udp", "dns", "http", "ssl"],
            "Machine Learning": ["algorithm", "model", "training", "prediction", "neural network", "regression", "classification", "clustering", "supervised", "unsupervised"],
            "Cloud Computing": ["aws", "azure", "gcp", "docker", "kubernetes", "microservice", "serverless", "scalability", "load balancing"]
        }

        skill_terms = technical_terms.get(skill_name, [])
        answer_lower = answer.lower()

        # Count occurrences of technical terms
        term_count = sum(1 for term in skill_terms if term in answer_lower)

        # Calculate score with a more forgiving approach
        # Even mentioning 2-3 relevant terms out of 10+ is good
        if skill_terms:
            # Use a logarithmic scale to be more forgiving
            accuracy_score = min((term_count / len(skill_terms)) * 2, 1.0)
            # But ensure a minimum score if some terms are found
            if term_count > 0 and accuracy_score < 0.3:
                accuracy_score = 0.3
        else:
            accuracy_score = 0.5

        return accuracy_score

    def analyze_clarity(self, answer):
        """Analyze clarity of the answer"""
        # Simple metrics for clarity:
        # 1. Average sentence length (shorter is clearer)
        # 2. Use of simple language (fewer complex words)

        sentences = sent_tokenize(answer)
        if not sentences:
            return 0.0

        # Average sentence length
        sentence_lengths = [len(word_tokenize(sent)) for sent in sentences]
        if not sentence_lengths:
            return 0.0
        avg_sentence_length = float(np.mean(sentence_lengths))

        # Score based on sentence length (ideal is around 15-20 words)
        diff = abs(avg_sentence_length - 17.5)
        ratio = diff / 35.0
        clarity_score = max(0.0, 1.0 - ratio)

        return float(clarity_score)

    def analyze_depth(self, answer):
        """Analyze depth of the answer"""
        # Depth can be measured by:
        # 1. Length of response
        # 2. Number of distinct concepts mentioned
        # 3. Use of examples

        word_count = len(word_tokenize(answer))

        # Normalize word count to a score (0-100 words = 0-1.0)
        depth_score = min(float(word_count) / 100.0, 1.0)

        return float(depth_score)

    def analyze_practical_examples(self, answer):
        """Analyze use of practical examples"""
        # Look for indicators of examples:
        # - Words like "for example", "such as", "like"
        # - Specific numbers or scenarios

        example_indicators = ["for example", "such as", "like", "consider", "imagine",
                             "in practice", "real world", "scenario", "case study"]

        example_count = sum(1 for indicator in example_indicators if indicator in answer.lower())

        # Score based on number of examples (0-3 examples = 0-1.0)
        example_score = min(float(example_count) / 3.0, 1.0)

        return float(example_score)

    def analyze_communication(self, answer):
        """Analyze communication effectiveness"""
        # Communication can be assessed by:
        # 1. Use of transition words (however, therefore, additionally)
        # 2. Logical flow (sentence structure)

        transition_words = ["however", "therefore", "additionally", "furthermore", "moreover",
                           "consequently", "nevertheless", "similarly", "otherwise", "finally"]

        transition_count = sum(1 for word in transition_words if word in answer.lower())

        # Score based on transitions (0-5 transitions = 0-1.0)
        communication_score = min(float(transition_count) / 5.0, 1.0)

        return float(communication_score)

    def analyze_voice_answer(self, answer, skill_name, expected_points=None):
        """Analyze a voice answer and generate results"""
        if not answer:
            return {
                "overall_score": 0.0,
                "criteria_scores": {},
                "feedback": "No answer provided"
            }

        # Analyze each criterion
        criteria_scores = {
            "technical_accuracy": self.analyze_technical_accuracy(answer, skill_name),
            "clarity": self.analyze_clarity(answer),
            "depth": self.analyze_depth(answer),
            "practical_examples": self.analyze_practical_examples(answer),
            "communication": self.analyze_communication(answer)
        }

        # Calculate overall score (weighted average)
        weights = {
            "technical_accuracy": 0.3,
            "clarity": 0.2,
            "depth": 0.2,
            "practical_examples": 0.15,
            "communication": 0.15
        }

        overall_score = sum(criteria_scores[criterion] * weights[criterion]
                           for criterion in criteria_scores)

        # Generate feedback
        feedback = self.generate_feedback(criteria_scores, expected_points)

        return {
            "overall_score": round(overall_score, 2),
            "criteria_scores": {k: round(v, 2) for k, v in criteria_scores.items()},
            "feedback": feedback
        }

    def generate_feedback(self, criteria_scores, expected_points=None):
        """Generate feedback based on criteria scores"""
        feedback_parts = []

        # Technical accuracy feedback
        if criteria_scores["technical_accuracy"] >= 0.8:
            feedback_parts.append("Excellent technical knowledge demonstrated.")
        elif criteria_scores["technical_accuracy"] >= 0.6:
            feedback_parts.append("Good technical understanding with minor gaps.")
        elif criteria_scores["technical_accuracy"] >= 0.4:
            feedback_parts.append("Moderate technical knowledge with room for improvement.")
        else:
            feedback_parts.append("Technical knowledge needs improvement.")

        # Clarity feedback
        if criteria_scores["clarity"] >= 0.8:
            feedback_parts.append("Very clear and easy to understand.")
        elif criteria_scores["clarity"] >= 0.6:
            feedback_parts.append("Generally clear with some areas for improvement.")
        else:
            feedback_parts.append("Could benefit from clearer explanations.")

        # Depth feedback
        if criteria_scores["depth"] >= 0.8:
            feedback_parts.append("Comprehensive coverage of the topic.")
        elif criteria_scores["depth"] >= 0.6:
            feedback_parts.append("Good depth with some additional details possible.")
        else:
            feedback_parts.append("Needs more detailed explanations.")

        # Practical examples feedback
        if criteria_scores["practical_examples"] >= 0.8:
            feedback_parts.append("Excellent use of practical examples.")
        elif criteria_scores["practical_examples"] >= 0.6:
            feedback_parts.append("Good use of examples to illustrate points.")
        else:
            feedback_parts.append("Could benefit from more real-world examples.")

        # Communication feedback
        if criteria_scores["communication"] >= 0.8:
            feedback_parts.append("Very effective communication skills.")
        elif criteria_scores["communication"] >= 0.6:
            feedback_parts.append("Good communication with minor improvements possible.")
        else:
            feedback_parts.append("Communication could be more structured.")

        return " ".join(feedback_parts)

    def evaluate_voice_response(self, response_data):
        """Evaluate a complete voice response with all criteria"""
        answer = response_data.get("answer", "")
        skill_name = response_data.get("skill_name", "General")
        prompt = response_data.get("prompt", "")
        expected_points = response_data.get("expected_points", [])

        # Analyze the answer
        analysis = self.analyze_voice_answer(answer, skill_name, expected_points)

        # Add prompt-specific information
        analysis["skill_name"] = skill_name
        analysis["prompt"] = prompt

        return analysis

def main():
    """Main function to demonstrate voice answer analysis"""
    print("Initializing Voice Answer Analysis System...")

    # Initialize analyzer
    analyzer = VoiceAnswerAnalyzer()

    # Load evaluation framework
    analyzer.load_voice_evaluation_framework()

    # Example voice responses for testing
    test_responses = [
        {
            "answer": "Python is a high-level programming language that is widely used for web development, data analysis, and artificial intelligence. It has a simple syntax that makes it easy to learn. For example, you can create a function in just a few lines of code. Python also has many libraries like NumPy and Pandas that make data manipulation easier.",
            "skill_name": "Python",
            "prompt": "Explain the fundamental concepts of Python",
            "expected_points": [
                "Python is a high-level programming language",
                "Simple syntax makes it beginner-friendly",
                "Used in web development, data analysis, AI",
                "Rich ecosystem of libraries"
            ]
        },
        {
            "answer": "Database normalization is the process of organizing data to minimize redundancy. There are several normal forms, including first, second, and third normal forms. This helps improve data integrity and reduces storage requirements. For instance, in a customer database, you would separate customer information from order information into different tables.",
            "skill_name": "Database",
            "prompt": "Explain database normalization and its benefits",
            "expected_points": [
                "Process of organizing data to minimize redundancy",
                "Different normal forms (1NF, 2NF, 3NF)",
                "Improves data integrity",
                "Reduces storage requirements"
            ]
        }
    ]

    print("\nAnalyzing voice responses...")
    for i, response in enumerate(test_responses, 1):
        print(f"\n--- Response {i} ---")
        print(f"Skill: {response['skill_name']}")
        print(f"Prompt: {response['prompt']}")
        print(f"Answer: {response['answer'][:100]}...")

        # Analyze the response
        result = analyzer.evaluate_voice_response(response)

        print(f"\nOverall Score: {result['overall_score']}")
        print("Criteria Scores:")
        for criterion, score in result['criteria_scores'].items():
            print(f"  {criterion.replace('_', ' ').title()}: {score}")
        print(f"\nFeedback: {result['feedback']}")

    print("\nVoice Answer Analysis System demonstration completed!")

if __name__ == "__main__":
    main()