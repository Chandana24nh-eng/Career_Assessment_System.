import json
import sys
sys.path.append('.')
from voice_answer_analyzer import VoiceAnswerAnalyzer

# Test data
test_data = {
    "answer": "Python is a high-level programming language with simple syntax. Moreover, it's widely used for web development, data analysis, and artificial intelligence. For example, you can create a function in just a few lines of code. Additionally, Python has many libraries like NumPy and Pandas that make data manipulation easier. Therefore, it's an excellent choice for beginners and professionals alike.",
    "skill_name": "Python",
    "prompt": "Explain the fundamental concepts of Python"
}

# Initialize analyzer
analyzer = VoiceAnswerAnalyzer()
analyzer.load_voice_evaluation_framework()

# Analyze the response
result = analyzer.evaluate_voice_response(test_data)
print(json.dumps(result, indent=2))