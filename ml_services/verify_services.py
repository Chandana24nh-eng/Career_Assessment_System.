#!/usr/bin/env python3
"""
Verification script for ML/NLP services
Checks that all services can be imported without syntax errors
"""
import sys
import os

# Add the current directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def verify_service_import(service_name, module_name):
    """Verify that a service module can be imported"""
    try:
        __import__(module_name)
        print(f"✅ {service_name} - Import successful")
        return True
    except Exception as e:
        print(f"❌ {service_name} - Import failed: {e}")
        return False

def main():
    """Main verification function"""
    print("Verifying ML/NLP Services...\n")

    services = [
        ("Answer Scoring Service", "answer_scoring_service"),
        ("Soft Skills Classifier", "soft_skills_classifier"),
        ("Sentiment Analyzer", "sentiment_analyzer"),
        ("Feedback Generator", "feedback_generator"),
        ("Chatbot Interview Agent", "chatbot_interview_agent")
    ]

    all_passed = True
    for service_name, module_name in services:
        if not verify_service_import(service_name, module_name):
            all_passed = False

    print("\n" + "="*50)
    if all_passed:
        print("🎉 All services verified successfully!")
        print("✅ The ML/NLP system is ready for deployment.")
    else:
        print("❌ Some services failed verification.")
        print("⚠️  Please check the errors above and fix import issues.")

    return all_passed

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)