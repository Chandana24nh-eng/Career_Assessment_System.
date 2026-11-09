# Career Assessment System - Technical Documentation

## System Overview

The Career Assessment System is a web-based application that helps users identify suitable career paths based on their skills and interests. The system provides personalized assessments with questions, coding challenges, and soft skills evaluations.

## Project Structure

```
CareerAssessmentSystem/
├── backend/
│   ├── server.js              # Main server file with all API endpoints
│   ├── package.json           # Node.js dependencies
│   └── package-lock.json      # Dependency lock file
├── frontend/
│   ├── index.html             # Main HTML file
│   ├── styles.css             # Styling
│   └── script.js              # Frontend logic
├── data/
│   ├── job_roles/
│   │   ├── technical.json     # List of technical job roles (100+ roles)
│   │   └── non_technical.json # List of non-technical job roles (100+ roles)
│   ├── skills/
│   │   ├── python.json        # Python skill questions and info
│   │   ├── java.json          # Java skill questions and info
│   │   ├── javascript.json    # JavaScript skill questions and info
│   │   ├── data_structures.json # Data Structures skill questions and info
│   │   ├── algorithms.json    # Algorithms skill questions and info
│   │   ├── machine_learning.json # Machine Learning skill questions and info
│   │   ├── communication.json # Communication skill questions and info
│   │   ├── problem_solving.json # Problem Solving skill questions and info
│   │   └── project_management.json # Project Management skill questions and info
│   ├── coding_tasks/
│   │   ├── python.json        # Python coding challenges
│   │   ├── java.json          # Java coding challenges
│   │   └── javascript.json    # JavaScript coding challenges
│   └── questions/             # (Directory for future expansion)
├── docs/
│   └── USER_GUIDE.md          # User guide
└── README.md                  # Project overview
```

## API Endpoints

### Authentication
- `POST /api/login` - User login/registration
  - Request: `{ "name": "string", "email": "string", "phone": "string" }`
  - Response: `{ "userId": "uuid", "name": "string", "email": "string", "phone": "string" }`

### Category Selection
- `GET /api/categories` - Get available categories
  - Response: `["Technical", "Non-Technical"]`

### Job Role Selection
- `GET /api/jobRoles?category=:category` - Get job roles for a category
  - Response: Array of job role strings

### Skill Display
- `GET /api/skills?jobRole=:jobRole` - Get required skills for a job role
  - Response: Array of skill strings

### Question Generation
- `POST /api/questions` - Generate questions for selected skills
  - Request: `{ "userId": "uuid", "jobRole": "string", "selectedSkills": ["skill1", "skill2"] }`
  - Response: `{ "assessmentId": "uuid", "questions": { "easy": [], "medium": [], "advanced": [] } }`

### Coding Tasks (Technical Only)
- `POST /api/codingTasks` - Get coding tasks for technical roles
  - Request: `{ "userId": "uuid", "selectedSkills": ["skill1", "skill2"] }`
  - Response: Array of coding task objects

### Soft Skills Assessment
- `GET /api/softSkills` - Get communication and problem-solving questions
  - Response: Array of soft skill question objects

### Results
- `POST /api/submitAnswers` - Submit user answers
  - Request: `{ "assessmentId": "uuid", "answers": { "questionId": answerIndex } }`
  - Response: `{ "message": "Answers submitted successfully" }`

- `GET /api/results/:assessmentId` - Get assessment results
  - Response: Detailed results object with scores and recommendations

## Data Structure

### Job Roles JSON Format
```json
{
  "category": "Technical|Non-Technical",
  "roles": ["Role 1", "Role 2", ...]
}
```

### Skills JSON Format
```json
{
  "skill": "Skill Name",
  "description": "Skill description",
  "job_roles": ["Role 1", "Role 2", ...],
  "questions": {
    "easy": [
      {
        "id": "unique-id",
        "question": "Question text",
        "options": ["Option 1", "Option 2", "Option 3", "Option 4"],
        "correct_answer": 0
      }
    ],
    "medium": [...],
    "advanced": [...]
  }
}
```

### Coding Tasks JSON Format
```json
{
  "skill": "Skill Name",
  "tasks": [
    {
      "id": "unique-id",
      "title": "Task title",
      "description": "Task description",
      "difficulty": "Easy|Medium|Hard",
      "template": "Code template",
      "testCases": [
        {
          "input": "Input data",
          "expected": "Expected output"
        }
      ]
    }
  ]
}
```

## Workflow Implementation

### 1. User Login
- User provides name, email, and phone
- Backend creates user record and returns userId

### 2. Category Selection
- User selects Technical or Non-Technical
- Backend returns appropriate job roles from JSON files

### 3. Job Role Selection
- User selects a job role
- Backend reads all skill JSON files and identifies skills associated with the selected job role

### 4. Skill Selection
- User selects skills they already know
- Selected skills are stored for question generation

### 5. Question Generation
- For each selected skill, backend reads the corresponding skill JSON file
- Questions are collected from easy, medium, and advanced levels (20-25 per level)
- Questions are randomized and returned to frontend

### 6. Technical Assessments
- For technical roles, backend reads coding task JSON files for selected skills
- 4-5 coding problems per selected skill are provided
- Tasks include templates and test cases

### 7. Soft Skills Assessment
- All users receive communication and problem-solving questions
- Backend returns randomized set of 4-5 questions

### 8. Results Calculation
- Backend calculates scores based on correct answers
- Skill proficiency is calculated per skill
- Personalized recommendations are generated

## Dataset Connections

### Job Roles to Skills
- Each job role JSON file contains a list of roles
- Each skill JSON file contains a list of associated job roles
- This bidirectional mapping allows flexible querying

### Skills to Questions
- Each skill JSON file contains questions organized by difficulty level
- Questions are tagged with the skill they belong to
- 20-25 questions per level per skill ensure comprehensive assessment

### Skills to Coding Tasks
- Each coding task JSON file contains tasks for a specific skill
- 4-5 tasks per skill provide adequate coding assessment
- Tasks include difficulty levels and test cases

## Scalability Features

### Modular Data Structure
- JSON files are organized by category (job roles, skills, coding tasks)
- Easy to add new skills, job roles, or questions
- No code changes required for data updates

### Dynamic Loading
- System only loads JSON files for selected skills
- Reduces memory usage and improves performance
- Allows for large datasets without performance impact

### Extensible Design
- New categories can be added by creating new JSON files
- Additional question levels can be added (e.g., expert level)
- New assessment types can be integrated

## Future Enhancements

### Text-to-Speech
- Implement voice-based question reading
- Add speech recognition for answer submission

### ML-based Scoring
- Use machine learning to improve scoring accuracy
- Implement adaptive question selection based on user performance

### Dashboard Analytics
- Add progress tracking and historical data
- Implement comparative analytics with other users

### Question Variety
- Implement algorithms to avoid repeat questions
- Add question tags for better categorization

## Deployment

### Prerequisites
- Node.js (version 12 or higher)
- npm (usually comes with Node.js)

### Installation
1. Navigate to the backend directory
2. Run `npm install` to install dependencies

### Running the Application
1. Start the server with `npm start`
2. Access the application at `http://localhost:3000`

### Customization
- Add new job roles by editing JSON files in `data/job_roles/`
- Add new skills by creating JSON files in `data/skills/`
- Add coding tasks by creating JSON files in `data/coding_tasks/`