import json
import sys
import os

# Add the current directory to the Python path
sys.path.insert(0, os.path.dirname(__file__))

def test_analyzers():
    """Test the voice analyzers"""

    # Test data
    test_input = {
        "answer": "In JavaScript, a variable is a container that holds a value. Variables are declared using var, let, or const keywords. The var keyword has function scope, while let and const have block scope. Const is used for values that should not be reassigned.",
        "expected_answer": "A variable is a container for storing data values. In JavaScript, variables are declared using var, let, or const.",
        "skill_name": "JavaScript",
        "prompt": "What is a variable in JavaScript?"
    }

    print("Testing voice analyzers...")
    print(f"Input: {json.dumps(test_input, indent=2)}")
    print()

    # Test advanced analyzer
    try:
        from advanced_voice_analyzer import AdvancedVoiceAnalyzer
        print("=== Testing Advanced Analyzer ===")

        analyzer = AdvancedVoiceAnalyzer()
        if analyzer.load_nlp_framework():
            result = analyzer.analyze_voice_answer(
                test_input["answer"],
                test_input["expected_answer"],
                test_input["skill_name"]
            )
            print("Advanced Analyzer Result:")
            print(json.dumps(result, indent=2))
        else:
            print("Failed to load NLP framework for advanced analyzer")
    except ImportError as e:
        print(f"Advanced analyzer not available: {e}")

    print()

    # Test basic analyzer
    try:
        from voice_answer_analyzer import VoiceAnswerAnalyzer
        print("=== Testing Basic Analyzer ===")

        analyzer = VoiceAnswerAnalyzer()
        analyzer.load_voice_evaluation_framework()
        result = analyzer.evaluate_voice_response(test_input)
        print("Basic Analyzer Result:")
        print(json.dumps(result, indent=2))
    except ImportError as e:
        print(f"Basic analyzer not available: {e}")

if __name__ == "__main__":
    test_analyzers()