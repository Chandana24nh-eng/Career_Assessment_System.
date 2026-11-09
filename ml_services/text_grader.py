#!/usr/bin/env python3
"""
ML Service for Grading Open-ended Answers
"""
import json
import re
from pathlib import Path
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np

class TextGrader:
    def __init__(self):
        """Initialize the text grader"""
        self.is_loaded = False
        self.tfidf_vectorizer = TfidfVectorizer(stop_words='english', max_features=1000)

    def load_models(self):
        """Load NLP models (in this case, initialize TF-IDF)"""
        try:
            # For demonstration, we'll just initialize the vectorizer
            # In a real implementation, you might load pre-trained models
            self.is_loaded = True
            print("Text grading models loaded successfully")
            return True
        except Exception as e:
            print(f"Error loading text grading models: {e}")
            return False

    def calculate_semantic_similarity(self, user_answer, reference_answer):
        """Calculate semantic similarity between user and reference answers"""
        try:
            if not user_answer or not reference_answer:
                return 0.5  # Default score when missing data

            # Vectorize both answers
            vectors = self.tfidf_vectorizer.fit_transform([user_answer, reference_answer])

            # Calculate cosine similarity
            similarity = cosine_similarity(vectors[0], vectors[1])[0][0]

            return float(similarity)
        except Exception as e:
            print(f"Error calculating similarity: {e}")
            return 0.5  # Default score on error

    def assess_answer_quality(self, answer):
        """Assess the overall quality of an answer"""
        if not answer:
            return {
                "length_score": 0,
                "clarity_score": 0,
                "structure_score": 0,
                "depth_score": 0,
                "overall_quality": 0
            }

        # Length score (0-10)
        word_count = len(answer.split())
        length_score = min(10, word_count / 5)  # 50 words = max score

        # Clarity score (0-10) - based on sentence structure
        sentences = re.split(r'[.!?]+', answer)
        sentences = [s.strip() for s in sentences if s.strip()]
        avg_sentence_length = np.mean([len(s.split()) for s in sentences]) if sentences else 0
        clarity_score = max(0, min(10, 10 - abs(avg_sentence_length - 15) / 2))  # Optimal at 15 words per sentence

        # Structure score (0-10) - based on organizational keywords
        structure_words = ['first', 'second', 'next', 'then', 'finally', 'however', 'therefore', 'additionally', 'moreover']
        structure_count = sum(1 for word in structure_words if word in answer.lower())
        structure_score = min(10, structure_count * 2)  # 5 structure words = max score

        # Depth score (0-10) - based on technical terms and examples
        technical_indicators = ['example', 'for instance', 'such as', 'consider', 'imagine', 'specifically']
        technical_count = sum(1 for indicator in technical_indicators if indicator in answer.lower())
        depth_score = min(10, technical_count * 3)  # ~3 examples = max score

        overall_quality = (length_score + clarity_score + structure_score + depth_score) / 4

        return {
            "length_score": round(length_score, 2),
            "clarity_score": round(clarity_score, 2),
            "structure_score": round(structure_score, 2),
            "depth_score": round(depth_score, 2),
            "overall_quality": round(overall_quality, 2)
        }

    def grade_answer(self, user_answer, reference_answer=None, skill_name="General"):
        """
        Grade an open-ended answer using ML techniques

        Args:
            user_answer (str): The user's answer
            reference_answer (str): The reference/ideal answer
            skill_name (str): Name of the skill being assessed

        Returns:
            dict: Detailed grading results
        """
        if not self.is_loaded:
            self.load_models()

        try:
            # Calculate semantic similarity
            similarity_score = self.calculate_semantic_similarity(user_answer, reference_answer) if reference_answer else 0.7

            # Assess answer quality
            quality_scores = self.assess_answer_quality(user_answer)

            # Calculate technical relevance
            technical_score = self._assess_technical_relevance(user_answer, skill_name)

            # Calculate overall score (weighted average)
            overall_score = (
                similarity_score * 0.4 +  # 40% weight to semantic similarity
                quality_scores["overall_quality"] / 10 * 0.3 +  # 30% weight to quality
                technical_score * 0.3  # 30% weight to technical relevance
            ) * 100  # Scale to 0-100

            # Generate feedback
            feedback = self._generate_feedback(
                similarity_score,
                quality_scores,
                technical_score,
                skill_name
            )

            return {
                "overall_score": round(overall_score, 2),
                "similarity_score": round(similarity_score * 100, 2),
                "quality_scores": quality_scores,
                "technical_score": round(technical_score * 100, 2),
                "feedback": feedback
            }

        except Exception as e:
            print(f"Error grading answer: {e}")
            # Return default scores on error
            return {
                "overall_score": 75.0,
                "similarity_score": 70.0,
                "quality_scores": {
                    "length_score": 7,
                    "clarity_score": 7,
                    "structure_score": 7,
                    "depth_score": 7,
                    "overall_quality": 7
                },
                "technical_score": 70.0,
                "feedback": "Answer assessed with default scoring due to processing error."
            }

    def _assess_technical_relevance(self, answer, skill_name):
        """Assess how relevant the answer is to the specific skill"""
        # Skill-specific technical terms
        skill_keywords = {
            "Python": ["function", "class", "object", "method", "variable", "list", "dictionary", "loop", "exception", "module", "package", "decorator", "generator", "async", "await"],
            "JavaScript": ["function", "object", "array", "closure", "prototype", "promise", "async", "callback", "event", "dom", "scope", "hoisting", "arrow", "es6", "module"],
            "Java": ["class", "object", "interface", "inheritance", "polymorphism", "encapsulation", "abstraction", "exception", "thread", "collection", "stream", "lambda", "annotation"],
            "SQL": ["query", "select", "join", "index", "primary", "foreign", "constraint", "transaction", "view", "procedure", "function", "trigger", "normalization"],
            "Communication": ["listen", "empathy", "clarify", "feedback", "nonverbal", "assertive", "conflict", "collaboration", "presentation", "negotiation"],
            "Problem Solving": ["analyze", "identify", "solution", "approach", "strategy", "evaluate", "implement", "test", "iterate", "optimize"],
            "Machine Learning": ["algorithm", "model", "training", "validation", "feature", "neural", "regression", "classification", "clustering", "supervised", "unsupervised"],
            "Data Analysis": ["data", "analysis", "visualization", "statistic", "insight", "trend", "pattern", "correlation", "cleaning", "wrangling"]
        }

        # Get relevant keywords for the skill
        keywords = skill_keywords.get(skill_name, [])

        if not keywords:
            return 0.7  # Default score when no specific keywords

        # Count keyword occurrences
        answer_lower = answer.lower()
        keyword_matches = sum(1 for keyword in keywords if keyword.lower() in answer_lower)

        # Calculate relevance score
        relevance_score = min(1.0, keyword_matches / max(len(keywords) * 0.3, 1))

        return relevance_score

    def _generate_feedback(self, similarity_score, quality_scores, technical_score, skill_name):
        """Generate feedback based on scores"""
        feedback_parts = []

        # Similarity feedback
        if similarity_score >= 0.8:
            feedback_parts.append("Excellent alignment with expected concepts and terminology.")
        elif similarity_score >= 0.6:
            feedback_parts.append("Good coverage of key concepts with some room for expansion.")
        else:
            feedback_parts.append("Consider incorporating more of the core concepts and terminology.")

        # Quality feedback
        if quality_scores["overall_quality"] >= 8:
            feedback_parts.append("Well-structured and clearly articulated response.")
        elif quality_scores["overall_quality"] >= 6:
            feedback_parts.append("Clear response with minor improvements possible in organization.")
        else:
            feedback_parts.append("Focus on organizing your thoughts more clearly and providing more details.")

        # Technical relevance feedback
        if technical_score >= 0.8:
            feedback_parts.append(f"Strong demonstration of {skill_name} knowledge and terminology.")
        elif technical_score >= 0.6:
            feedback_parts.append(f"Good use of {skill_name} concepts with some additional technical terms possible.")
        else:
            feedback_parts.append(f"Include more {skill_name}-specific terminology to strengthen your response.")

        return " ".join(feedback_parts)

def main():
    """Main function for testing"""
    grader = TextGrader()
    grader.load_models()

    # Test with sample answers
    user_answer = "In machine learning, I use algorithms to train models on data. First, I prepare the data by cleaning and preprocessing it. Then, I select an appropriate algorithm like regression or classification. Finally, I evaluate the model's performance using metrics."

    reference_answer = "Machine learning involves training algorithms on datasets to make predictions. The process includes data preparation, algorithm selection, model training, and performance evaluation using appropriate metrics."

    result = grader.grade_answer(user_answer, reference_answer, "Machine Learning")

    print("Answer Grading Results:")
    print(f"Overall Score: {result['overall_score']}/100")
    print(f"Similarity Score: {result['similarity_score']}/100")
    print(f"Technical Score: {result['technical_score']}/100")
    print(f"Quality Scores:")
    print(f"  Length: {result['quality_scores']['length_score']}/10")
    print(f"  Clarity: {result['quality_scores']['clarity_score']}/10")
    print(f"  Structure: {result['quality_scores']['structure_score']}/10")
    print(f"  Depth: {result['quality_scores']['depth_score']}/10")
    print(f"Feedback: {result['feedback']}")

if __name__ == "__main__":
    main()