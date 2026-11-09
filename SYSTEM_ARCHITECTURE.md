# Career Assessment System - Microservices Architecture

## 1. High-Level Architecture

```
Frontend (React + Code Editor)
  ↕ REST / WebSocket
API Gateway (Express/Nginx)
  ↕
Auth Service (JWT)
Interview Session Service (Node/Express)  ↔ Redis (session state)
Question Bank Service (Node/Express)       ↔ Postgres (questions + metadata)
Evaluation Service (Python/Flask)         ↔ ML/NLP Models (Torch)
├── Chatbot Interview Agent (Python/Flask)    ↔ NLP Services
Code Runner Service (isolated)            ↔ Docker sandbox / Firecracker
Media Service (optional)                  ↔ S3 (recordings)
Analytics & Reporting Service             ↔ Postgres / Clickhouse
```

## 2. Component Implementation Status

### ✅ Database Layer
- **PostgreSQL Schema**: Implemented question and session models
- **Tables**:
  - `questions` - Stores all interview questions with metadata
  - `interview_sessions` - Tracks interview progress
  - `session_answers` - Stores candidate answers
- **Configuration**: Environment-based configuration with `.env` file

### ✅ Backend Services
- **Interview Service**: REST API for interview flow management
  - Session creation and tracking
  - Question retrieval by round and track
  - Answer submission and storage
  - Round evaluation and scoring
  - Results generation

- **Evaluation Service**: Multi-modal answer evaluation
  - MCQ exact-match scoring
  - Coding answer keyword and structure analysis
  - Open-ended answer semantic similarity approximation
  - Weighted scoring based on question type

- **Code Runner Service**: Secure code execution
  - Isolated Python code execution
  - Test case validation
  - Timeout and safety controls
  - Basic security checks

- **Scoring Service**: Final score calculation
  - Weighted round scoring (technical vs non-technical)
  - Pass/fail determination
  - Recommendation generation

### ✅ Frontend Components
- **Coding Editor**: Monaco editor integration for code writing
- **Timer Component**: Countdown timer for interview rounds
- **Progress Bar**: Visual indication of interview progress
- **Mic Recorder**: Audio recording component (optional)
- **Pages**:
  - Interview instructions
  - Interview runner
  - Results display

### ⏳ Infrastructure (Requires Setup)
- **Docker Compose**: Configuration for PostgreSQL and Redis
- **Environment Config**: `.env` file for service configuration

## 3. Data Model Implementation

### Questions Table
```sql
CREATE TABLE questions (
  id UUID PRIMARY KEY,
  role TEXT,            -- e.g. "backend_engineer", "product_manager"
  track TEXT,           -- "technical" | "non-technical"
  round INT,
  type TEXT,            -- "mcq" | "coding" | "situational" | "personality" | "logical"
  difficulty TEXT,      -- "easy"|"medium"|"hard"
  question_text TEXT,
  options JSONB,        -- for MCQ [{id:'A', text:'...'}]
  canonical_answer JSONB, -- expected outputs, test cases, keywords
  eval_strategy TEXT,   -- "auto"|"manual"|"hybrid"
  tags TEXT[],          -- e.g. ['algorithms','dp']
  created_by UUID,
  created_at TIMESTAMP DEFAULT now()
);
```

### Sample canonical_answer for coding:
```json
{
  "language": "python",
  "tests": [
    {"input": "5", "output": "120"},
    {"input": "0", "output": "1"}
  ],
  "timeout_sec": 3
}
```

## 4. API Endpoints

### Essential Endpoints:
- `POST /api/interview/start` - Initialize interview session
- `GET /api/interview/question?session_id=&round=` - Get question for round
- `POST /api/interview/submit` - Submit answer
- `POST /api/interview/evaluate` - Evaluate round
- `GET /api/interview/results` - Get final results

### Session Payload Example:
```json
{
 "session_id": "uuid",
 "user_id": "uuid",
 "role": "backend_engineer",
 "current_round": 2,
 "scores": {"round1": 8}
}
```

## 5. Evaluation Architecture

### Components:
1. **MCQ Evaluation**: Exact-match scoring
2. **Coding Evaluation**:
   - Keyword matching
   - Structural analysis
   - Test case execution (when sandbox available)
3. **Open-ended Evaluation**:
   - Keyword coverage
   - Semantic similarity approximation
   - Rubric-based scoring

### ML/NLP Approach:
- **Embeddings**: sentence-transformers for semantic similarity
- **Classification**: Pre-trained models for competency classification
- **Hybrid Scoring**: Combination of similarity and keyword matching

## 6. Scoring Strategy

### Technical Track Weights:
- MCQ: 15%
- Coding: 45%
- Problem-solving: 30%
- HR: 10%

### Non-Technical Track Weights:
- Personality: 25%
- Situational: 30%
- Communication: 25%
- Logical: 20%

## 7. Next Steps for Full Implementation

1. **Infrastructure Setup**:
   - Run `docker-compose up` to start PostgreSQL and Redis
   - Initialize database tables with `python init_db.py`
   - Seed questions with `python seed_questions.py`

2. **Enhanced Security**:
   - Implement Firecracker/LXC for code execution isolation
   - Add rate limiting and input validation
   - Implement proper authentication and authorization

3. **Advanced ML Features**:
   - Integrate sentence-transformers for better semantic analysis
   - Add sentiment analysis for voice/text responses
   - Implement confidence scoring models

4. **Production Deployment**:
   - Containerize services with Docker
   - Set up Kubernetes orchestration
   - Implement monitoring and logging
   - Add backup and disaster recovery

This architecture provides a solid foundation for a scalable, secure, and intelligent interview assessment system.