# Career Assessment System - User Guide

## Getting Started

1. **Start the Server**:
   - Open a terminal/command prompt
   - Navigate to the `backend` directory
   - Run `npm start`
   - The server will start on `http://localhost:3000`

2. **Access the Application**:
   - Open your web browser
   - Navigate to `http://localhost:3000`

## Using the Application

### 1. Login
- Enter your name, email, and phone number
- Click "Start Assessment"

### 2. Category Selection
- Choose between "Technical" or "Non-Technical" career paths
- Click on the corresponding button

### 3. Job Role Selection
- Browse or search for a job role that interests you
- Click on the job role to select it

### 4. Skill Selection
- Review the skills required for your selected job role
- Click on the skills you already know
- Click "Confirm Skills" when finished

### 5. Question Assessment
- Answer questions at three difficulty levels:
  1. Easy
  2. Medium
  3. Advanced
- Select the best answer for each question
- Click "Next Question" to proceed

### 6. Technical Assessments (Technical Roles Only)
- Complete coding challenges related to your selected skills
- Write your solutions in the provided text areas
- Click "Submit Coding Tasks" when finished

### 7. Soft Skills Assessment (All Roles)
- Answer communication and problem-solving questions
- Provide detailed responses in the text areas
- Click "Submit Responses" when finished

### 8. Results
- View your assessment results
- See skill proficiency levels
- Get personalized recommendations for improvement

## System Features

### Modular Data Structure
- Job roles stored in `data/job_roles/`
- Skills stored in `data/skills/`
- Questions organized by difficulty level
- Easy to update and maintain

### Dynamic Question Generation
- Questions generated based on selected skills
- Three difficulty levels: Easy, Medium, Advanced
- Randomized question selection for variety

### Technical and Non-Technical Paths
- Specialized coding challenges for technical roles
- Communication and problem-solving assessments for all roles
- Role-specific skill evaluations

## API Endpoints

For developers who want to integrate with the system:

### Authentication
- `POST /api/login` - User registration

### Category & Job Roles
- `GET /api/categories` - Available career categories
- `GET /api/jobRoles?category=:category` - Job roles by category

### Skills & Questions
- `GET /api/skills?jobRole=:jobRole` - Required skills for a job
- `POST /api/questions` - Generate assessment questions

### Assessments
- `POST /api/codingTasks` - Coding challenges (technical roles)
- `GET /api/softSkills` - Communication questions
- `POST /api/submitAnswers` - Submit assessment answers
- `GET /api/results/:assessmentId` - Assessment results

## Customization

### Adding Job Roles
1. Edit `data/job_roles/technical.json` or `data/job_roles/non_technical.json`
2. Add new job roles to the "roles" array

### Adding Skills
1. Create a new JSON file in `data/skills/`
2. Follow the structure of existing skill files
3. Include questions for easy, medium, and advanced levels

### Adding Questions
1. Edit existing skill JSON files
2. Add questions to the appropriate difficulty level
3. Include question text, options, and correct answer index

## Troubleshooting

### Server Won't Start
- Ensure Node.js is installed
- Check that all dependencies are installed (`npm install`)
- Verify no other applications are using port 3000

### Data Not Loading
- Check that JSON files are properly formatted
- Verify file paths in the server.js file
- Ensure the data directory structure is correct

### Browser Compatibility
- The application works best on modern browsers (Chrome, Firefox, Edge)
- JavaScript must be enabled

## Future Enhancements

1. **Text-to-Speech**: Voice-based question reading
2. **ML-based Scoring**: Intelligent scoring and recommendations
3. **Dashboard Analytics**: Detailed analytics and progress tracking
4. **Voice Answer Evaluations**: Speech recognition for answer submission
5. **Question Variety**: Advanced algorithms to avoid repeat questions