# Career Assessment System - Running Services

The Career Assessment System is now running with the following services:

## Web Application
- **Backend API**: http://localhost:5000
- **Frontend UI**: http://localhost:3000

## ML/NLP Services
- **Answer Scoring Service**: http://localhost:5001
- **Soft Skills Classifier**: http://localhost:5002
- **Sentiment Analyzer**: http://localhost:5003
- **Feedback Generator**: http://localhost:5004
- **Chatbot Interview Agent**: http://localhost:5005

## Service Status
✅ **Backend Service**: Running (with fallback for PostgreSQL/Redis)
✅ **Frontend Service**: Running
✅ **Answer Scoring Service**: Running
✅ **Soft Skills Classifier**: Running
✅ **Sentiment Analyzer**: Running
✅ **Feedback Generator**: Running
✅ **Chatbot Interview Agent**: Running

## How to Stop Services
To stop each service, press `Ctrl+C` in its respective terminal window.

## Notes
- The backend service is running with warnings about PostgreSQL and Redis not being available (since Docker is not running)
- The system will use fallback mechanisms for database storage
- All services are accessible on the ports listed above