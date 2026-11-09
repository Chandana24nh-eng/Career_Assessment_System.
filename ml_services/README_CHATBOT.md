# Chatbot Interview Agent Service

This service implements the Chatbot Interview Agent (Model 4) for conducting dynamic mock interviews with users.

## Overview

The Chatbot Interview Agent is responsible for:
- Conducting mock interviews dynamically
- Pulling next questions from dataset based on role and round
- Evaluating user responses using other NLP models
- Providing real-time follow-ups or hints
- Managing interview session flow

## Features

- **Dynamic Question Selection**: Pulls questions based on job role and assessment type
- **Response Evaluation**: Integrates with other ML services to evaluate answers
- **Adaptive Interaction**: Provides follow-up questions or hints based on response quality
- **Session Management**: Tracks interview progress and maintains state
- **Multi-level Support**: Supports easy, medium, and advanced level questions

## API Endpoints

### Health Check
```
GET /health
```
Returns service status

### Initialize Session
```
POST /initialize_session
```
Initializes a new interview session

**Request Body:**
```json
{
  "user_id": "string",
  "job_role": "string",
  "assessment_type": "string" // technical, soft-skills, combined
}
```

**Response:**
```json
{
  "session_id": "string",
  "message": "string",
  "job_role": "string",
  "assessment_type": "string"
}
```

### Get Next Question
```
POST /get_question
```
Retrieves the next question in the interview

**Request Body:**
```json
{
  "session_id": "string",
  "api_endpoints": {
    "answer_scoring_url": "string",
    "soft_skills_url": "string",
    "sentiment_url": "string"
  }
}
```

**Response:**
```json
{
  "question": {
    "id": "string",
    "question": "string",
    "type": "string",
    "expected_answer": "string",
    "keywords": ["string"]
  },
  "question_number": "integer",
  "total_questions": "integer",
  "progress": "float"
}
```

### Evaluate Response
```
POST /evaluate_response
```
Evaluates a user's response to a question

**Request Body:**
```json
{
  "session_id": "string",
  "user_response": "string",
  "question_data": {
    "id": "string",
    "question": "string",
    "expected_answer": "string",
    "keywords": ["string"]
  },
  "api_endpoints": {
    "answer_scoring_url": "string",
    "soft_skills_url": "string",
    "sentiment_url": "string"
  }
}
```

**Response:**
```json
{
  "answer_score": "float",
  "soft_skills": "object",
  "sentiment": "string",
  "feedback": "string",
  "follow_up_needed": "boolean",
  "hint_suggested": "boolean",
  "follow_up_prompt": "string"
}
```

## Running the Service

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Run the service:
```bash
python chatbot_interview_agent.py
```

The service will start on port 5005.

## Integration with Other Services

The chatbot integrates with other ML services:
- Answer Scoring Service (port 5001)
- Soft Skills Classifier (port 5002)
- Sentiment Analyzer (port 5003)
- Feedback Generator (port 5004)

Ensure these services are running before starting the chatbot service.

## Testing

Run the test script to verify functionality:
```bash
python test_chatbot_agent.py
```