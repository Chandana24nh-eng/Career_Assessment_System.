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

def analyze_technical_accuracy_debug(answer, skill_name):
    """Debug version of analyze_technical_accuracy"""
    # This would typically involve checking for specific technical terms
    # For now, we'll use a simple keyword-based approach
    technical_terms = {
        "Python": ["function", "class", "variable", "loop", "list", "dictionary", "module"],
        "Java": ["class", "interface", "method", "object", "inheritance", "polymorphism"],
        "JavaScript": ["function", "object", "array", "closure", "prototype", "async"],
        "Database": ["query", "table", "index", "join", "transaction", "normalization"],
        "Networking": ["protocol", "ip", "router", "firewall", "bandwidth", "latency"]
    }

    skill_terms = technical_terms.get(skill_name, [])
    answer_lower = answer.lower()

    print(f"Skill: {skill_name}")
    print(f"Skill terms to look for: {skill_terms}")
    print(f"Answer: {answer_lower}")

    # Count occurrences of technical terms
    found_terms = []
    for term in skill_terms:
        if term in answer_lower:
            found_terms.append(term)

    print(f"Found terms: {found_terms}")

    term_count = len(found_terms)
    accuracy_score = min(term_count / len(skill_terms), 1.0) if skill_terms else 0.5

    print(f"Term count: {term_count}, Total terms: {len(skill_terms)}, Score: {accuracy_score}")

    return accuracy_score

# Test with the sample answers
test_answer_1 = "Python is a high-level programming language that is widely used for web development, data analysis, and artificial intelligence. It has a simple syntax that makes it easy to learn. For example, you can create a function in just a few lines of code. Python also has many libraries like NumPy and Pandas that make data manipulation easier."

test_answer_2 = "Database normalization is the process of organizing data to minimize redundancy. There are several normal forms, including first, second, and third normal forms. This helps improve data integrity and reduces storage requirements. For instance, in a customer database, you would separate customer information from order information into different tables."

print("=== Debug Test 1: Python ===")
score1 = analyze_technical_accuracy_debug(test_answer_1, "Python")

print("\n=== Debug Test 2: Database ===")
score2 = analyze_technical_accuracy_debug(test_answer_2, "Database")