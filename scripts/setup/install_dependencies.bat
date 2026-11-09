@echo off
echo Installing Career Assessment System Dependencies...
echo ==================================================
echo Installing backend dependencies...
cd /d "c:\Users\raksh\Career_Assessment_System\career_assessment_system\backend"
npm install
echo.
echo Installing root dependencies...
cd /d "c:\Users\raksh\Career_Assessment_System\career_assessment_system"
npm install
echo ==================================================
echo Dependency installation completed!
pause