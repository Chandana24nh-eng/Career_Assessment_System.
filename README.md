# Career Assessment System

A comprehensive interview assessment platform supporting both technical and non-technical evaluations with intelligent answer evaluation and modern web interface.

## Features

### Interview Tracks
- **Technical Track**: Coding challenges, MCQs, system design
- **Non-Technical Track**: Personality assessment, situational questions, communication tasks

### Question Types
- Multiple Choice Questions (MCQ)
- Coding Challenges
- Situational Questions
- Personality Assessments
- Logical Puzzles

### Intelligent Evaluation
- Automated scoring for MCQs and coding challenges
- Keyword and semantic analysis for open-ended questions
- Weighted scoring based on question type and difficulty
- Personalized feedback and recommendations

## Architecture

```
Frontend (React + Monaco Editor)
  ↓ ↑
API Gateway
  ↓ ↑
Microservices:
├── Auth Service (JWT)
├── Interview Session Service ↔ Redis
├── Question Bank Service ↔ PostgreSQL
├── Evaluation Service ↔ ML Models
├── Chatbot Interview Agent ↔ NLP Services
├── Code Runner Service ↔ Sandbox
└── Analytics Service ↔ Data Warehouse
```

## Tech Stack

### Backend
- **Framework**: Flask (Python)
- **Database**: PostgreSQL
- **Cache**: Redis
- **Containerization**: Docker

### Frontend
- **Framework**: React with Vite
- **Editor**: Monaco Editor
- **Styling**: Tailwind CSS

### ML/NLP
- **Libraries**: Sentence Transformers, Custom Evaluation Models
- **Services**: Answer Scoring, Soft Skills Detection, Sentiment Analysis, Feedback Generation, Chatbot Interview Agent

## Quick Start

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd career-assessment-system
   ```

2. **Start infrastructure**
   ```bash
   docker-compose up -d
   ```

   *Note: If Docker is not available, the system will use fallback mechanisms*

3. **Install backend dependencies**
   ```bash
   cd backend
   pip install -r requirements.txt
   ```

   *On Windows with PowerShell, if `&&` chaining doesn't work, run commands separately:*
   ```powershell
   cd backend
   python -m pip install -r requirements.txt
   ```

4. **Initialize database**
   ```bash
   python init_db.py
   python seed_questions.py
   ```

5. **Start backend server**
   ```bash
   python main.py
   ```

6. **Install frontend dependencies**
   ```bash
   cd ../frontend
   npm install
   ```

   *On Windows with PowerShell, if `&&` chaining doesn't work, run commands separately:*
   ```powershell
   cd frontend
   npm install
   ```

7. **Start frontend development server**
   ```bash
   npm run dev
   ```

   *The frontend will run on http://localhost:3000 (or another available port if 3000 is occupied)*

## API Endpoints

- `POST /api/interview/start` - Start new interview session
- `GET /api/interview/question/:session_id` - Get question for current round
- `POST /api/interview/submit` - Submit answer
- `POST /api/interview/evaluate/:session_id/:round` - Evaluate round
- `GET /api/interview/results/:session_id` - Get final results

## ML Services

The system includes several ML/NLP microservices:

- **Answer Scoring Service** (Port 5001): Evaluates open-ended answers using semantic similarity
- **Soft Skills Classifier** (Port 5002): Analyzes soft skills from responses
- **Sentiment Analyzer** (Port 5003): Determines sentiment of text responses
- **Feedback Generator** (Port 5004): Generates personalized feedback
- **Chatbot Interview Agent** (Port 5005): Powers conversational interview experiences

## Project Structure

```
career-assessment-system/
├── backend/
│   ├── controllers/
│   ├── models/
│   ├── routes/
│   ├── services/
│   ├── seed_questions.py
│   └── main.py
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   ├── pages/
│   │   └── App.jsx
│   └── index.html
├── data/
│   └── questions/
├── docker-compose.yml
└── README.md
```

## Contributing

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a pull request

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Contact

For questions or support, please open an issue on the GitHub repository.