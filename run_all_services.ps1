# PowerShell script to run all services for Career Assessment System

Write-Host "Starting Career Assessment System..." -ForegroundColor Green

# Start backend service
Write-Host "Starting backend service on port 5000..." -ForegroundColor Yellow
Start-Process -FilePath "python" -ArgumentList "main.py" -WorkingDirectory "backend"

Start-Sleep -Seconds 5

# Start frontend service
Write-Host "Starting frontend service on port 3000..." -ForegroundColor Yellow
Start-Process -FilePath "npm" -ArgumentList "run", "dev" -WorkingDirectory "frontend"

Start-Sleep -Seconds 5

# Start ML services
Write-Host "Starting ML services..." -ForegroundColor Yellow

# Answer Scoring Service on port 5001
Start-Process -FilePath "python" -ArgumentList "answer_scoring_service.py" -WorkingDirectory "ml_services"

Start-Sleep -Seconds 3

# Soft Skills Classifier on port 5002
Start-Process -FilePath "python" -ArgumentList "soft_skills_classifier.py" -WorkingDirectory "ml_services"

Start-Sleep -Seconds 3

# Sentiment Analyzer on port 5003
Start-Process -FilePath "python" -ArgumentList "sentiment_analyzer.py" -WorkingDirectory "ml_services"

Start-Sleep -Seconds 3

# Feedback Generator on port 5004
Start-Process -FilePath "python" -ArgumentList "feedback_generator.py" -WorkingDirectory "ml_services"

Start-Sleep -Seconds 3

# Chatbot Interview Agent on port 5005
Start-Process -FilePath "python" -ArgumentList "chatbot_interview_agent.py" -WorkingDirectory "ml_services"

Start-Sleep -Seconds 3

# Career Coach Chatbot on port 5006
Start-Process -FilePath "python" -ArgumentList "career_coach_chatbot.py" -WorkingDirectory "ml_services"

Write-Host "All services started successfully!" -ForegroundColor Green
Write-Host "Backend: http://localhost:5000" -ForegroundColor Cyan
Write-Host "Frontend: http://localhost:3000" -ForegroundColor Cyan
Write-Host "Answer Scoring Service: http://localhost:5001" -ForegroundColor Cyan
Write-Host "Soft Skills Classifier: http://localhost:5002" -ForegroundColor Cyan
Write-Host "Sentiment Analyzer: http://localhost:5003" -ForegroundColor Cyan
Write-Host "Feedback Generator: http://localhost:5004" -ForegroundColor Cyan
Write-Host "Chatbot Interview Agent: http://localhost:5005" -ForegroundColor Cyan
Write-Host "Career Coach Chatbot: http://localhost:5006" -ForegroundColor Cyan
Write-Host "" -ForegroundColor Green
Write-Host "Press Ctrl+C in each terminal window to stop the services." -ForegroundColor Green