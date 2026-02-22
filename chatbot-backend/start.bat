@echo off
REM Start script for AI Chatbot Backend (Windows)

echo ========================================
echo Starting AI Chatbot Backend...
echo ========================================
echo.

REM Check if .env exists
if not exist .env (
    echo ERROR: .env file not found!
    echo Please run setup.bat first and configure your API keys
    pause
    exit /b 1
)

REM Activate virtual environment if it exists
if exist venv\Scripts\activate.bat (
    echo Activating virtual environment...
    call venv\Scripts\activate.bat
) else (
    echo WARNING: Virtual environment not found
    echo Please run setup.bat first
    pause
    exit /b 1
)

echo.
echo Starting server on http://localhost:8001
echo API Docs: http://localhost:8001/docs
echo.
echo Press Ctrl+C to stop the server
echo.

python run.py
