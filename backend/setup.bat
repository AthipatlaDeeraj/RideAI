@echo off
echo ==================================
echo Ride Aggregator Backend Setup
echo ==================================
echo.

REM Check if virtual environment exists
if not exist "venv\" (
    echo Creating virtual environment...
    python -m venv venv
    echo.
)

REM Activate virtual environment
echo Activating virtual environment...
call venv\Scripts\activate.bat

REM Install dependencies
echo.
echo Installing dependencies...
pip install --upgrade pip
pip install -r requirements.txt

REM Create .env if it doesn't exist
if not exist ".env" (
    echo.
    echo Creating .env file from .env.example...
    copy .env.example .env
    echo.
    echo ⚠️  IMPORTANT: Edit the .env file and set your MongoDB URL and SECRET_KEY
    echo.
)

echo.
echo ==================================
echo Setup Complete!
echo ==================================
echo.
echo Next steps:
echo 1. Make sure MongoDB is running
echo 2. Edit .env file with your configuration
echo 3. Run: python -m app.main
echo    OR: uvicorn app.main:app --reload
echo.
pause
