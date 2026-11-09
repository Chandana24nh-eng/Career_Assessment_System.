# Career Assessment System - File Structure

## Project Overview

This document provides an overview of the file structure and purpose of each component in the Career Assessment System.

## Directory Structure

```
career_assessment_system/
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
│   │   └── non_technical.json # List of non-technical job roles (200+ roles)
│   ├── skills/
│   │   ├── python.json        # Python skill questions (500+ questions)
│   │   ├── java.json          # Java skill questions (500+ questions)
│   │   ├── communication.json # Communication skill questions (500+ questions)
│   │   ├── problem_solving.json # Problem Solving skill questions (500+ questions)
│   │   ├── algorithms.json    # Algorithms skill questions
│   │   ├── data_structures.json # Data Structures skill questions
│   │   ├── javascript.json    # JavaScript skill questions
│   │   ├── machine_learning.json # Machine Learning skill questions
│   │   └── project_management.json # Project Management skill questions
│   ├── coding_tasks/
│   │   ├── python.json        # Python coding challenges (8 tasks)
│   │   ├── java.json          # Java coding challenges (8 tasks)
│   │   └── javascript.json    # JavaScript coding challenges (5 tasks)
│   └── questions/             # (Directory for future expansion)
├── docs/
│   ├── TECHNICAL_DOCUMENTATION.md # Technical implementation details
│   └── REQUIREMENTS_IMPLEMENTATION.md # Requirements fulfillment documentation
├── README.md                  # Project overview and setup instructions
└── generate_questions.py      # Script for generating large question datasets
```

## Backend Files

### server.js
- Main application server
- Implements all API endpoints
- Handles user authentication, job role selection, skill mapping, question generation
- Manages assessment state and results calculation
- Serves frontend files

### package.json
- Lists Node.js dependencies
- Defines start scripts
- Contains project metadata

## Frontend Files

### index.html
- Main application page
- Contains all UI components for the multi-step assessment process
- Includes forms for login, category selection, job role selection, skill selection
- Question display interfaces for different difficulty levels
- Results dashboard

### styles.css
- Responsive styling for all UI components
- Visual design for forms, buttons, question cards, and results display
- Mobile-friendly layout

### script.js
- Client-side JavaScript for user interactions
- API communication with backend
- State management for the assessment flow
- Dynamic content rendering

## Data Files

### Job Roles (data/job_roles/)

#### technical.json
- Contains 100+ technical job roles
- Categories include Software Engineering, Data Science, DevOps, etc.
- Used to populate job role selection for technical category

#### non_technical.json
- Contains 200+ non-technical job roles
- Categories include HR, Marketing, Sales, Project Management, etc.
- Used to populate job role selection for non-technical category

### Skills (data/skills/)

#### python.json
- Contains 500+ Python questions
- 200 Easy, 200 Medium, 100 Advanced questions
- Includes job role mappings for roles requiring Python skills
- Questions cover core Python concepts, libraries, and best practices

#### java.json
- Contains 500+ Java questions
- 200 Easy, 200 Medium, 100 Advanced questions
- Includes job role mappings for roles requiring Java skills
- Questions cover core Java concepts, frameworks, and best practices

#### communication.json
- Contains 500+ Communication skill questions
- 200 Easy, 200 Medium, 100 Advanced questions
- Includes job role mappings for roles requiring communication skills
- Questions cover verbal, written, and non-verbal communication

#### problem_solving.json
- Contains 500+ Problem Solving questions
- 200 Easy, 200 Medium, 100 Advanced questions
- Includes job role mappings for roles requiring problem-solving skills
- Questions cover analytical thinking, decision making, and creative problem solving

#### Other skill files
- algorithms.json, data_structures.json, javascript.json, machine_learning.json, project_management.json
- Contain additional skill questions for a comprehensive assessment

### Coding Tasks (data/coding_tasks/)

#### python.json
- Contains 8 Python coding challenges
- 4-5 tasks per difficulty level (Easy, Medium, Hard)
- Each task includes description, template code, and test cases

#### java.json
- Contains 8 Java coding challenges
- 4-5 tasks per difficulty level (Easy, Medium, Hard)
- Each task includes description, template code, and test cases

#### javascript.json
- Contains 5 JavaScript coding challenges
- 4-5 tasks per difficulty level (Easy, Medium, Hard)
- Each task includes description, template code, and test cases

## Documentation Files

### docs/TECHNICAL_DOCUMENTATION.md
- Detailed technical implementation guide
- API endpoint documentation
- Data structure specifications
- System architecture overview

### docs/REQUIREMENTS_IMPLEMENTATION.md
- Mapping of system features to project requirements
- Verification of all specified functionality
- Testing results and validation

### README.md
- Project overview
- Setup and installation instructions
- Quick start guide
- Contribution guidelines

## Utility Files

### generate_questions.py
- Python script for generating large question datasets
- Template-based question generation
- Can create 500+ questions for any skill
- Maintains proper JSON structure for integration

## Key Features of File Organization

1. **Modular Design**: Each skill and job category has its own file
2. **Scalability**: Easy to add new skills, job roles, or questions
3. **Separation of Concerns**: Data, backend, frontend, and documentation are separate
4. **JSON Format**: Human-readable and easily editable data files
5. **Consistent Structure**: All files follow predictable naming and structure conventions

## Data Relationships

1. **Job Roles → Skills**: Each job role JSON file lists roles in that category
2. **Skills → Job Roles**: Each skill JSON file lists job roles requiring that skill
3. **Skills → Questions**: Each skill JSON file contains 500+ questions organized by difficulty
4. **Skills → Coding Tasks**: Each coding task JSON file contains challenges for that skill

This structure enables:
- Dynamic loading of only required data
- Easy maintenance and updates
- Scalable addition of new content
- Efficient querying and mapping between entities