@echo off
echo Setting up Career Assessment System...
echo ======================================
echo.

echo 1. Opening project in VS Code...
echo ================================
call open_in_vscode.bat
echo.

echo 2. Installing dependencies...
echo ===========================
call install_dependencies.bat
echo.

echo 3. Starting server...
echo ==================
call start_server.bat
echo.

echo Setup completed!
pause