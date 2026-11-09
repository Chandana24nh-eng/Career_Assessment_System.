# Career Assessment System - Python Backend

This is the Python backend implementation for the Career Assessment & Recommendation System using Flask.

## Project Structure

```
backend/
├── main.py                 # Entry point
├── requirements.txt        # Python dependencies
├── routes/                 # API endpoints
│   ├── categories_api.py
│   ├── jobroles_api.py
│   ├── skills_api.py
│   ├── questions_api.py
│   ├── submit_api.py
│   ├── analysis_api.py
│   ├── recommendation_api.py
│   └── chatbot_api.py
├── ml/                     # Machine Learning components
│   ├── scoring_model.py
│   ├── nlp_text_analysis.py
│   ├── voice_analysis.py
│   ├── analysis_engine.py
│   ├── recommendation_engine.py
│   ├── chatbot/
│   │   ├── chatbot_engine.py
│   │   └── dialogue_manager.py
│   ├── data/
│   │   ├── category_to_jobrole.json
│   │   └── jobrole_to_skills.json
│   └── utils/
│       ├── data_loader.py
│       └── evaluator.py
```

## Setup

1. Create a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Run the server:
   ```bash
   python main.py
   ```

The server will start on http://localhost:5000

## API Endpoints

### Categories
- `GET /api/categories` - Get job categories

### Job Roles
- `GET /api/jobRoles?category=:category` - Get job roles by category

### Skills
- `GET /api/skills?jobRole=:jobRole` - Get skills for a job role

### Questions
- `POST /api/questions` - Generate questions for selected skills
- `GET /api/questions/:assessmentId/:level` - Get questions by level

### Submission
- `POST /api/submitAssessment` - Submit user answers

### Analysis
- `GET /api/analyzeResults/:assessmentId` - Get analysis results

### Recommendations
- `GET /api/recommendations/:assessmentId` - Get career recommendations

### Chatbot
- `POST /api/chatbot/message` - Send message to chatbot

## ML Components

### Scoring Model
Combines all scores to generate overall assessment results.

### NLP Text Analysis
Analyzes sentiment, grammar, and keywords in text responses.

### Voice Analysis
Assesses tone, pronunciation, and fluency in voice responses.

### Analysis Engine
Identifies strengths and weaknesses from assessment results.

### Recommendation Engine
Predicts best career paths using ML and rule-based mapping.

### Chatbot Engine
Generates improvement plans and career guidance.

## Data Files

### category_to_jobrole.json
Maps categories to job roles.

### jobrole_to_skills.json
Maps job roles to required skills.