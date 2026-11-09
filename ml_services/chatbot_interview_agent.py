#!/usr/bin/env python3
"""
Chatbot Interview Agent Service
Conducts dynamic mock interviews by pulling questions, evaluating responses, and providing follow-ups
"""
import json
import sys
import random
import re
from flask import Flask, request, jsonify
from flask_cors import CORS
import requests

class ChatbotInterviewAgent:
    def __init__(self):
        """Initialize the chatbot interview agent"""
        self.session_data = {}
        self.question_history = {}

        # Load predefined responses
        self.responses = {
            'greeting': [
                "Hello! I'm your interview assistant. I'll be asking you questions to assess your skills.",
                "Hi there! Let's begin the interview. I'll ask you some questions and provide feedback.",
                "Welcome to your mock interview! I'll guide you through questions tailored to your role."
            ],
            'follow_up': [
                "That's interesting. Can you tell me more about that?",
                "I see. How would you approach this differently in a real scenario?",
                "Good point. What challenges do you think you might face with this approach?",
                "Interesting perspective. Can you give me a concrete example?"
            ],
            'hint': [
                "Think about how you might solve this practically.",
                "Consider both technical and interpersonal aspects of this question.",
                "Remember to provide specific examples from your experience.",
                "Try to structure your response with clear points."
            ],
            'transition': [
                "Let's move on to the next question.",
                "Great response! Now let's try another question.",
                "Thanks for that answer. Here's another question for you."
            ]
        }

    def initialize_session(self, user_id, job_role, assessment_type="combined"):
        """
        Initialize a new interview session

        Args:
            user_id (str): Unique identifier for the user
            job_role (str): The job role being assessed
            assessment_type (str): Type of assessment (technical, soft-skills, combined)

        Returns:
            dict: Session information
        """
        session_id = f"session_{user_id}_{random.randint(1000, 9999)}"

        self.session_data[session_id] = {
            'user_id': user_id,
            'job_role': job_role,
            'assessment_type': assessment_type,
            'current_level': 'easy',
            'question_index': 0,
            'total_questions': 0,
            'responses': [],
            'scores': []
        }

        self.question_history[session_id] = {
            'easy': [],
            'medium': [],
            'advanced': []
        }

        return {
            'session_id': session_id,
            'message': random.choice(self.responses['greeting']),
            'job_role': job_role,
            'assessment_type': assessment_type
        }

    def get_next_question(self, session_id, api_endpoints=None):
        """
        Get the next question for the interview

        Args:
            session_id (str): The session identifier
            api_endpoints (dict): Dictionary of API endpoints for ML services

        Returns:
            dict: Question data or completion message
        """
        if session_id not in self.session_data:
            return {'error': 'Invalid session'}

        session = self.session_data[session_id]

        # For demo purposes, we'll simulate questions
        # In a real implementation, this would call the backend questions API
        questions = self._get_demo_questions(session['job_role'], session['assessment_type'])

        # Check if we've completed all questions
        if session['question_index'] >= len(questions):
            return self._generate_final_summary(session_id)

        # Get the next question
        question = questions[session['question_index']]
        session['question_index'] += 1

        # Track question history
        self.question_history[session_id][session['current_level']].append(question['id'])

        return {
            'question': question,
            'question_number': session['question_index'],
            'total_questions': len(questions),
            'progress': (session['question_index'] / len(questions)) * 100
        }

    def evaluate_response(self, session_id, user_response, question_data, api_endpoints=None):
        """
        Evaluate user response using ML/NLP models

        Args:
            session_id (str): The session identifier
            user_response (str): The user's response to the question
            question_data (dict): The question that was asked
            api_endpoints (dict): Dictionary of API endpoints for ML services

        Returns:
            dict: Evaluation results and feedback
        """
        if session_id not in self.session_data:
            return {'error': 'Invalid session'}

        # Initialize default scores
        evaluation = {
            'answer_score': 50,  # Default score
            'soft_skills': {},
            'sentiment': 'neutral',
            'feedback': 'Thank you for your response.',
            'follow_up_needed': False,
            'hint_suggested': False
        }

        # Call ML services if endpoints are provided
        if api_endpoints:
            try:
                # Evaluate answer quality using answer scoring service
                if 'answer_scoring_url' in api_endpoints and question_data.get('expected_answer'):
                    scoring_result = self._call_answer_scoring_service(
                        api_endpoints['answer_scoring_url'],
                        user_response,
                        question_data['expected_answer'],
                        question_data.get('keywords')
                    )
                    if scoring_result:
                        evaluation['answer_score'] = scoring_result.get('combined_score', 50)
                        evaluation['feedback'] = scoring_result.get('feedback', evaluation['feedback'])

                # Detect soft skills using soft skills classifier
                if 'soft_skills_url' in api_endpoints:
                    soft_skills_result = self._call_soft_skills_service(
                        api_endpoints['soft_skills_url'],
                        user_response
                    )
                    if soft_skills_result:
                        evaluation['soft_skills'] = soft_skills_result

                # Analyze sentiment using sentiment analyzer
                if 'sentiment_url' in api_endpoints:
                    sentiment_result = self._call_sentiment_service(
                        api_endpoints['sentiment_url'],
                        user_response
                    )
                    if sentiment_result:
                        evaluation['sentiment'] = sentiment_result.get('sentiment', 'neutral')

            except Exception as e:
                print(f"Error calling ML services: {e}")

        # Store response data
        session = self.session_data[session_id]
        response_data = {
            'question_id': question_data.get('id'),
            'response': user_response,
            'score': evaluation['answer_score'],
            'timestamp': self._get_current_timestamp()
        }
        session['responses'].append(response_data)
        session['scores'].append(evaluation['answer_score'])

        # Determine if follow-up or hint is needed based on score
        if evaluation['answer_score'] < 40:
            evaluation['hint_suggested'] = True
            evaluation['follow_up_prompt'] = random.choice(self.responses['hint'])
        elif 40 <= evaluation['answer_score'] < 70:
            evaluation['follow_up_needed'] = True
            evaluation['follow_up_prompt'] = random.choice(self.responses['follow_up'])
        else:
            evaluation['follow_up_prompt'] = random.choice(self.responses['transition'])

        return evaluation

    def _call_answer_scoring_service(self, url, candidate_answer, expected_answer, keywords=None):
        """Call the answer scoring microservice"""
        try:
            payload = {
                'candidate_answer': candidate_answer,
                'expected_answer': expected_answer
            }
            if keywords:
                payload['keywords'] = keywords

            response = requests.post(url, json=payload, timeout=10)
            if response.status_code == 200:
                return response.json()
        except Exception as e:
            print(f"Error calling answer scoring service: {e}")
        return None

    def _call_soft_skills_service(self, url, text):
        """Call the soft skills classifier microservice"""
        try:
            payload = {'text': text}
            response = requests.post(url, json=payload, timeout=10)
            if response.status_code == 200:
                return response.json()
        except Exception as e:
            print(f"Error calling soft skills service: {e}")
        return None

    def _call_sentiment_service(self, url, text):
        """Call the sentiment analyzer microservice"""
        try:
            payload = {'text': text}
            response = requests.post(url, json=payload, timeout=10)
            if response.status_code == 200:
                return response.json()
        except Exception as e:
            print(f"Error calling sentiment service: {e}")
        return None

    def _get_demo_questions(self, job_role, assessment_type):
        """Generate demo questions for the interview"""
        # This is a simplified version - in reality, this would call the questions API
        base_questions = [
            {
                'id': 'q1',
                'question': f"As a {job_role}, how would you explain the importance of continuous learning in your field?",
                'type': 'text',
                'expected_answer': "Continuous learning is essential in technology fields because technologies evolve rapidly. Staying updated ensures professionals can leverage new tools, methodologies, and best practices. It also helps in career advancement and staying competitive in the job market.",
                'keywords': ['continuous learning', 'technology', 'evolution', 'career advancement']
            },
            {
                'id': 'q2',
                'question': "Describe a challenging project you worked on and how you overcame obstacles.",
                'type': 'text',
                'expected_answer': "In a recent project, we faced tight deadlines and technical challenges with integrating multiple systems. I organized daily standups to track progress, broke down complex tasks into manageable pieces, and collaborated closely with team members to resolve blockers quickly. We successfully delivered the project on time.",
                'keywords': ['challenging project', 'obstacles', 'team collaboration', 'problem solving']
            },
            {
                'id': 'q3',
                'question': "How do you approach working with a team that has diverse skill sets and backgrounds?",
                'type': 'text',
                'expected_answer': "I believe diversity in teams leads to better solutions. I approach collaboration by actively listening to different perspectives, respecting varying expertise levels, and facilitating knowledge sharing. I adapt my communication style to ensure everyone understands technical concepts and feels valued for their contributions.",
                'keywords': ['diverse team', 'collaboration', 'communication', 'knowledge sharing']
            }
        ]

        # Add technical questions for technical roles
        if 'developer' in job_role.lower() or 'engineer' in job_role.lower() or assessment_type == 'technical':
            base_questions.extend([
                {
                    'id': 'q4',
                    'question': "Explain the difference between synchronous and asynchronous programming.",
                    'type': 'text',
                    'expected_answer': "Synchronous programming executes code sequentially, blocking further execution until the current operation completes. Asynchronous programming allows multiple operations to run concurrently without blocking, using callbacks, promises, or async/await patterns to handle results when they become available.",
                    'keywords': ['synchronous', 'asynchronous', 'blocking', 'concurrent']
                },
                {
                    'id': 'q5',
                    'question': "What are the benefits of using version control systems like Git?",
                    'type': 'text',
                    'expected_answer': "Version control systems track changes to code over time, enable collaboration among developers, allow branching and merging of features, provide backup and recovery mechanisms, and maintain a history of who made what changes and why.",
                    'keywords': ['version control', 'Git', 'collaboration', 'branching']
                }
            ])

        return base_questions

    def _generate_final_summary(self, session_id):
        """Generate a final summary of the interview"""
        if session_id not in self.session_data:
            return {'error': 'Invalid session'}

        session = self.session_data[session_id]

        # Calculate average score
        avg_score = 0
        if session['scores']:
            avg_score = sum(session['scores']) / len(session['scores'])

        # Generate performance feedback
        if avg_score >= 80:
            performance = "Excellent performance! Your answers demonstrated strong knowledge and clear communication."
        elif avg_score >= 60:
            performance = "Good performance overall. With some refinement, you'll be well-prepared for real interviews."
        else:
            performance = "There's room for improvement. Focus on providing more specific examples and clearer explanations."

        return {
            'completed': True,
            'message': 'Congratulations! You have completed the mock interview.',
            'average_score': round(avg_score, 2),
            'total_questions': len(session['responses']),
            'performance_summary': performance,
            'next_steps': 'Review your answers and consider areas for improvement.'
        }

    def _get_current_timestamp(self):
        """Get current timestamp"""
        from datetime import datetime
        return datetime.now().isoformat()

# Flask app for the microservice
app = Flask(__name__)
CORS(app)
chatbot_agent = ChatbotInterviewAgent()

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({"status": "healthy", "service": "chatbot-interview-agent"})

@app.route('/initialize_session', methods=['POST'])
def initialize_session():
    """Initialize a new interview session"""
    try:
        data = request.get_json()
        user_id = data.get('user_id')
        job_role = data.get('job_role')
        assessment_type = data.get('assessment_type', 'combined')

        if not user_id or not job_role:
            return jsonify({"error": "user_id and job_role are required"}), 400

        session_info = chatbot_agent.initialize_session(user_id, job_role, assessment_type)
        return jsonify(session_info)

    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/get_question', methods=['POST'])
def get_next_question():
    """Get the next question in the interview"""
    try:
        data = request.get_json()
        session_id = data.get('session_id')
        api_endpoints = data.get('api_endpoints', {})

        if not session_id:
            return jsonify({"error": "session_id is required"}), 400

        question_data = chatbot_agent.get_next_question(session_id, api_endpoints)
        return jsonify(question_data)

    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/evaluate_response', methods=['POST'])
def evaluate_response():
    """Evaluate user's response to a question"""
    try:
        data = request.get_json()
        session_id = data.get('session_id')
        user_response = data.get('user_response')
        question_data = data.get('question_data')
        api_endpoints = data.get('api_endpoints', {})

        if not session_id or not user_response or not question_data:
            return jsonify({"error": "session_id, user_response, and question_data are required"}), 400

        evaluation = chatbot_agent.evaluate_response(session_id, user_response, question_data, api_endpoints)
        return jsonify(evaluation)

    except Exception as e:
        return jsonify({"error": str(e)}), 500

def main():
    """Main function to run the service"""
    print("Starting Chatbot Interview Agent service...")
    print("Service will be available at http://localhost:5005")
    app.run(host='0.0.0.0', port=5005, debug=False)

if __name__ == "__main__":
    main()