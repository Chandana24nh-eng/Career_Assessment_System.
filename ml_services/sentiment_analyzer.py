#!/usr/bin/env python3
"""
ML Service for Sentiment Analysis
Analyzes the emotional tone of text responses
"""
import json
import sys
import re
from flask import Flask, request, jsonify
from flask_cors import CORS

class SentimentAnalyzer:
    def __init__(self):
        """Initialize the sentiment analyzer"""
        self.is_loaded = True
        # Define sentiment keywords
        self.positive_words = [
            'good', 'great', 'excellent', 'amazing', 'wonderful', 'fantastic', 'brilliant',
            'outstanding', 'superb', 'terrific', 'fabulous', 'incredible', 'awesome',
            'perfect', 'ideal', 'optimal', 'efficient', 'effective', 'successful',
            'confident', 'capable', 'skilled', 'talented', 'strong', 'powerful',
            'happy', 'pleased', 'satisfied', 'delighted', 'thrilled', 'excited'
        ]

        self.negative_words = [
            'bad', 'terrible', 'awful', 'horrible', 'dreadful', 'poor', 'weak',
            'ineffective', 'useless', 'worthless', 'failed', 'failure', 'mistake',
            'wrong', 'incorrect', 'inadequate', 'insufficient', 'lacking', 'missing',
            'difficult', 'hard', 'challenging', 'complicated', 'complex', 'confusing',
            'sad', 'unhappy', 'disappointed', 'frustrated', 'angry', 'annoyed'
        ]

    def analyze_sentiment(self, text):
        """
        Analyze the sentiment of text using keyword matching

        Args:
            text (str): The text to analyze

        Returns:
            dict: Sentiment analysis results
        """
        try:
            # Convert to lowercase for matching
            text_lower = text.lower()

            # Count positive and negative words
            positive_count = sum(1 for word in self.positive_words if word in text_lower)
            negative_count = sum(1 for word in self.negative_words if word in text_lower)

            # Calculate sentiment score (-1 to 1)
            total_sentiment_words = positive_count + negative_count
            if total_sentiment_words > 0:
                polarity = (positive_count - negative_count) / total_sentiment_words
            else:
                polarity = 0.0

            # Classify sentiment
            if polarity > 0.1:
                sentiment_label = "positive"
            elif polarity < -0.1:
                sentiment_label = "negative"
            else:
                sentiment_label = "neutral"

            # Convert to percentages
            polarity_percent = round(polarity * 100, 2)
            confidence = round(abs(polarity) * 100, 2)

            return {
                "sentiment": {
                    "label": sentiment_label,
                    "polarity": polarity_percent,  # -100 to 100
                    "confidence": confidence
                },
                "subjectivity": {
                    "label": "neutral",
                    "score": 50.0,
                    "confidence": 50.0
                },
                "feedback": self._generate_feedback(sentiment_label, "neutral", polarity_percent, 50.0)
            }
        except Exception as e:
            print(f"Error analyzing sentiment: {e}")
            return {
                "sentiment": {
                    "label": "neutral",
                    "polarity": 0.0,
                    "confidence": 50.0
                },
                "subjectivity": {
                    "label": "neutral",
                    "score": 50.0,
                    "confidence": 50.0
                },
                "feedback": "Unable to analyze sentiment due to processing error."
            }

    def _generate_feedback(self, sentiment_label, subjectivity_label, polarity, subjectivity):
        """Generate feedback based on sentiment analysis"""
        feedback_parts = []

        # Sentiment feedback
        if sentiment_label == "positive":
            feedback_parts.append("Positive tone detected, showing confidence and enthusiasm.")
        elif sentiment_label == "negative":
            feedback_parts.append("Negative tone detected. Consider adjusting your delivery to sound more confident.")
        else:
            feedback_parts.append("Neutral tone detected, which is appropriate for professional settings.")

        # Subjectivity feedback
        if subjectivity_label == "subjective":
            feedback_parts.append("Response shows personal perspective and opinion.")
        else:
            feedback_parts.append("Response maintains an objective, factual tone.")

        return " ".join(feedback_parts)

# Flask app for the microservice
app = Flask(__name__)
CORS(app)
analyzer = SentimentAnalyzer()

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({"status": "healthy", "service": "sentiment-analyzer"})

@app.route('/analyze_sentiment', methods=['POST'])
def analyze_sentiment():
    """Analyze sentiment of a text response"""
    try:
        data = request.get_json()

        text = data.get('text', '')

        if not text:
            return jsonify({"error": "Text is required"}), 400

        # Analyze sentiment
        result = analyzer.analyze_sentiment(text)

        return jsonify(result)

    except Exception as e:
        return jsonify({"error": str(e)}), 500

def main():
    """Main function to run the service"""
    print("Starting sentiment analyzer service...")
    print("Starting Flask server on port 5003...")
    app.run(host='0.0.0.0', port=5003, debug=False)

if __name__ == "__main__":
    main()