@echo off
echo Starting all ML/NLP services...

echo Starting Answer Scoring Service on port 5001...
start "Answer Scoring Service" cmd /k "python answer_scoring_service.py"

timeout /t 5 /nobreak >nul

echo Starting Soft Skills Classifier on port 5002...
start "Soft Skills Classifier" cmd /k "python soft_skills_classifier.py"

timeout /t 5 /nobreak >nul

echo Starting Sentiment Analyzer on port 5003...
start "Sentiment Analyzer" cmd /k "python sentiment_analyzer.py"

timeout /t 5 /nobreak >nul

echo Starting Feedback Generator on port 5004...
start "Feedback Generator" cmd /k "python feedback_generator.py"

timeout /t 5 /nobreak >nul

echo Starting Chatbot Interview Agent on port 5005...
start "Chatbot Interview Agent" cmd /k "python chatbot_interview_agent.py"

timeout /t 5 /nobreak >nul

echo Starting Career Coach Chatbot on port 5006...
start "Career Coach Chatbot" cmd /k "python career_coach_chatbot.py"

echo All services started!
echo Answer Scoring Service: http://localhost:5001
echo Soft Skills Classifier: http://localhost:5002
echo Sentiment Analyzer: http://localhost:5003
echo Feedback Generator: http://localhost:5004
echo Chatbot Interview Agent: http://localhost:5005
echo Career Coach Chatbot: http://localhost:5006
echo Press any key to exit...
pause >nul