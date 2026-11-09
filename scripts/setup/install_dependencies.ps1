Write-Host "Installing Career Assessment System Dependencies..." -ForegroundColor Green
Write-Host "==================================================" -ForegroundColor Green

Write-Host "Installing backend dependencies..." -ForegroundColor Yellow
Set-Location -Path "c:\Users\raksh\Career_Assessment_System\career_assessment_system\backend"
npm install

Write-Host ""
Write-Host "Installing root dependencies..." -ForegroundColor Yellow
Set-Location -Path "c:\Users\raksh\Career_Assessment_System\career_assessment_system"
npm install

Write-Host "==================================================" -ForegroundColor Green
Write-Host "Dependency installation completed!" -ForegroundColor Green