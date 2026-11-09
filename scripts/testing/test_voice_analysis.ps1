Write-Host "Testing Voice Analysis Endpoint..." -ForegroundColor Green
Write-Host "=================================" -ForegroundColor Green

Set-Location -Path "c:\Users\raksh\Career_Assessment_System\career_assessment_system"
node test_voice_endpoint.js

Write-Host "=================================" -ForegroundColor Green
Write-Host "Test completed" -ForegroundColor Green