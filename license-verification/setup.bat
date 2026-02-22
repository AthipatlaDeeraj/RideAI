@echo off
echo === Setting up Driver License OCR Verification ===
echo.

REM Check if Python is installed
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ERROR: Python is not installed or not in PATH
    pause
    exit /b 1
)

echo Installing Python dependencies...
pip install -r requirements.txt

echo.
echo Creating .env file from example...
if not exist .env (
    copy .env.example .env
    echo .env file created. Please edit it with your API keys.
) else (
    echo .env already exists, skipping...
)

echo.
echo Creating uploads directory...
if not exist uploads mkdir uploads

echo.
echo === Setup Complete! ===
echo.
echo Next steps:
echo 1. Edit .env file with your API keys (optional - mock mode works without them)
echo 2. Run: python run.py
echo 3. Visit: http://localhost:8003/docs
echo.
pause
