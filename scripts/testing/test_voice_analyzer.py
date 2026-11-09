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

# Add the parent directory to the Python path to import the voice answer analyzer
import sys
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from voice_answer_analyzer import VoiceAnswerAnalyzer

def main():
    """Test the voice answer analyzer with better examples"""
    print("Testing Voice Answer Analysis System...")

    # Initialize analyzer
    analyzer = VoiceAnswerAnalyzer()

    # Load evaluation framework
    analyzer.load_voice_evaluation_framework()

    # Better test responses with more technical content and transition words
    test_responses = [
        {
            "answer": "Python is a high-level programming language with simple syntax. Moreover, it's widely used for web development, data analysis, and artificial intelligence. For example, you can create a function in just a few lines of code. Additionally, Python has many libraries like NumPy and Pandas that make data manipulation easier. Therefore, it's an excellent choice for beginners and professionals alike.",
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
            "answer": "Database normalization is the process of organizing data to minimize redundancy. Furthermore, there are several normal forms, including first, second, and third normal forms. Consequently, this helps improve data integrity and reduces storage requirements. For instance, in a customer database, you would separate customer information from order information into different tables. However, over-normalization can sometimes impact performance.",
            "skill_name": "Database",
            "prompt": "Explain database normalization and its benefits",
            "expected_points": [
                "Process of organizing data to minimize redundancy",
                "Different normal forms (1NF, 2NF, 3NF)",
                "Improves data integrity",
                "Reduces storage requirements"
            ]
        },
        {
            "answer": "Machine learning is a subset of artificial intelligence that enables computers to learn from data. Specifically, there are supervised and unsupervised learning approaches. For example, regression algorithms predict continuous values, whereas classification algorithms predict categories. Moreover, neural networks can model complex patterns in data. Therefore, machine learning is transforming industries from healthcare to finance.",
            "skill_name": "Machine Learning",
            "prompt": "Describe the key concepts in machine learning",
            "expected_points": [
                "Enables computers to learn from data",
                "Supervised and unsupervised learning",
                "Regression and classification algorithms",
                "Neural networks for complex patterns"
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

    print("\nVoice Answer Analysis System test completed!")

if __name__ == "__main__":
    main()