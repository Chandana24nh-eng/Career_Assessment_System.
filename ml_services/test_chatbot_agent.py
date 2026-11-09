#!/usr/bin/env python3
"""
Test script for the Chatbot Interview Agent
Demonstrates how to use the chatbot interview agent service
"""
import requests
import json
import time

# Configuration
CHATBOT_SERVICE_URL = "http://localhost:5005"

def test_chatbot_agent():
    """Test the chatbot interview agent service"""
    print("Testing Chatbot Interview Agent...")

    # 1. Initialize a session
    print("\n1. Initializing session...")
    init_data = {
        "user_id": "test_user_123",
        "job_role": "Software Engineer",
        "assessment_type": "combined"
    }

    try:
        response = requests.post(f"{CHATBOT_SERVICE_URL}/initialize_session", json=init_data)
        if response.status_code == 200:
            session_info = response.json()
            session_id = session_info.get('session_id')
            print(f"Session initialized: {session_id}")
            print(f"Message: {session_info.get('message')}")
        else:
            print(f"Error initializing session: {response.text}")
            return
    except Exception as e:
        print(f"Error connecting to service: {e}")
        return

    # 2. Get first question
    print("\n2. Getting first question...")
    question_data = {
        "session_id": session_id,
        "api_endpoints": {
            "answer_scoring_url": "http://localhost:5001/evaluate_answer",
            "soft_skills_url": "http://localhost:5002/detect_soft_skills",
            "sentiment_url": "http://localhost:5003/analyze_sentiment"
        }
    }

    try:
        response = requests.post(f"{CHATBOT_SERVICE_URL}/get_question", json=question_data)
        if response.status_code == 200:
            question = response.json()
            print(f"Question: {question.get('question', {}).get('question')}")
            print(f"Progress: {question.get('progress', 0)}%")
        else:
            print(f"Error getting question: {response.text}")
    except Exception as e:
        print(f"Error getting question: {e}")

    # 3. Simulate user response and evaluation
    print("\n3. Evaluating response...")
    user_response = "Continuous learning is very important in software engineering because technologies change rapidly. I regularly read technical blogs, take online courses, and participate in hackathons to stay updated with the latest trends."

    evaluation_data = {
        "session_id": session_id,
        "user_response": user_response,
        "question_data": {
            "id": "q1",
            "question": "As a Software Engineer, how would you explain the importance of continuous learning in your field?",
            "expected_answer": "Continuous learning is essential in technology fields because technologies evolve rapidly. Staying updated ensures professionals can leverage new tools, methodologies, and best practices. It also helps in career advancement and staying competitive in the job market.",
            "keywords": ["continuous learning", "technology", "evolution", "career advancement"]
        },
        "api_endpoints": {
            "answer_scoring_url": "http://localhost:5001/evaluate_answer",
            "soft_skills_url": "http://localhost:5002/detect_soft_skills",
            "sentiment_url": "http://localhost:5003/analyze_sentiment"
        }
    }

    try:
        response = requests.post(f"{CHATBOT_SERVICE_URL}/evaluate_response", json=evaluation_data)
        if response.status_code == 200:
            evaluation = response.json()
            print(f"Answer Score: {evaluation.get('answer_score')}")
            print(f"Sentiment: {evaluation.get('sentiment')}")
            print(f"Feedback: {evaluation.get('feedback')}")
            print(f"Follow-up needed: {evaluation.get('follow_up_needed')}")
        else:
            print(f"Error evaluating response: {response.text}")
    except Exception as e:
        print(f"Error evaluating response: {e}")

    print("\nTest completed!")

if __name__ == "__main__":
    test_chatbot_agent()