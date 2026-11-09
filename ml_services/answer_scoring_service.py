#!/usr/bin/env python3
"""
ML/NLP Service for Answer Scoring
Implements semantic similarity using Sentence Transformers for evaluating open-ended answers
"""
import json
import sys
import numpy as np
from sentence_transformers import SentenceTransformer, util
from flask import Flask, request, jsonify
from flask_cors import CORS

class AnswerScoringService:
    def __init__(self):
        """Initialize the answer scoring service"""
        self.model = None
        self.is_loaded = False

    def load_model(self):
        """Load the sentence transformer model"""
        try:
            # Using all-MiniLM-L6-v2 - a lightweight but effective model for semantic similarity
            self.model = SentenceTransformer('all-MiniLM-L6-v2')
            self.is_loaded = True
            print("Sentence transformer model loaded successfully")
            return True
        except Exception as e:
            print(f"Error loading sentence transformer model: {e}")
            return False

    def calculate_similarity(self, candidate_answer, expected_answer):
        """
        Calculate semantic similarity between candidate and expected answers

        Args:
            candidate_answer (str): The user's answer
            expected_answer (str): The reference/expected answer

        Returns:
            float: Similarity score between 0 and 1
        """
        if not self.is_loaded:
            self.load_model()

        try:
            # Encode both answers
            candidate_embedding = self.model.encode(candidate_answer, convert_to_tensor=True)
            expected_embedding = self.model.encode(expected_answer, convert_to_tensor=True)

            # Calculate cosine similarity
            similarity = util.cos_sim(candidate_embedding, expected_embedding).item()

            # Ensure score is between 0 and 1
            return max(0.0, min(1.0, similarity))
        except Exception as e:
            print(f"Error calculating similarity: {e}")
            # Return a neutral score on error
            return 0.5

    def score_answer(self, candidate_answer, expected_answer, keywords=None):
        """
        Score an answer based on semantic similarity and keyword matching

        Args:
            candidate_answer (str): The user's answer
            expected_answer (str): The reference/expected answer
            keywords (list): List of expected keywords

        Returns:
            dict: Detailed scoring results
        """
        # Calculate semantic similarity
        semantic_score = self.calculate_similarity(candidate_answer, expected_answer)

        # Calculate keyword coverage if keywords provided
        keyword_score = 0.0
        if keywords:
            keyword_score = self._calculate_keyword_coverage(candidate_answer, keywords)

        # Combined score (70% semantic similarity, 30% keyword coverage)
        combined_score = (semantic_score * 0.7) + (keyword_score * 0.3) if keywords else semantic_score

        return {
            "semantic_score": round(semantic_score * 100, 2),
            "keyword_score": round(keyword_score * 100, 2) if keywords else None,
            "combined_score": round(combined_score * 100, 2),
            "feedback": self._generate_feedback(semantic_score, keyword_score, keywords)
        }

    def _calculate_keyword_coverage(self, answer, keywords):
        """Calculate how many expected keywords are present in the answer"""
        if not keywords:
            return 0.0

        answer_lower = answer.lower()
        matched_keywords = sum(1 for keyword in keywords if keyword.lower() in answer_lower)
        return matched_keywords / len(keywords)

    def _generate_feedback(self, semantic_score, keyword_score, keywords):
        """Generate feedback based on scores"""
        feedback_parts = []

        # Semantic similarity feedback
        if semantic_score >= 0.8:
            feedback_parts.append("Excellent alignment with expected concepts and terminology.")
        elif semantic_score >= 0.6:
            feedback_parts.append("Good coverage of key concepts with some room for expansion.")
        else:
            feedback_parts.append("Consider incorporating more of the core concepts and terminology.")

        # Keyword feedback if keywords were provided
        if keywords is not None:
            if keyword_score >= 0.8:
                feedback_parts.append("Strong demonstration of required terminology.")
            elif keyword_score >= 0.6:
                feedback_parts.append("Good use of key terms with some additional vocabulary possible.")
            else:
                feedback_parts.append("Include more of the required technical terms to strengthen your response.")

        return " ".join(feedback_parts)

# Flask app for the microservice
app = Flask(__name__)
CORS(app)
scoring_service = AnswerScoringService()

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({"status": "healthy", "service": "answer-scoring-service"})

@app.route('/evaluate_answer', methods=['POST'])
def evaluate_answer():
    """Evaluate an answer using semantic similarity and keyword matching"""
    try:
        data = request.get_json()

        candidate_answer = data.get('candidate_answer', '')
        expected_answer = data.get('expected_answer', '')
        keywords = data.get('keywords', None)

        if not candidate_answer or not expected_answer:
            return jsonify({"error": "Both candidate_answer and expected_answer are required"}), 400

        # Score the answer
        result = scoring_service.score_answer(candidate_answer, expected_answer, keywords)

        return jsonify(result)

    except Exception as e:
        return jsonify({"error": str(e)}), 500

def main():
    """Main function to run the service"""
    print("Loading answer scoring service...")
    if scoring_service.load_model():
        print("Starting Flask server on port 5001...")
        app.run(host='0.0.0.0', port=5001, debug=False)
    else:
        print("Failed to load model")
        sys.exit(1)

if __name__ == "__main__":
    main()