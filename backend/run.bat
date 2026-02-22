@echo off
echo Starting Ride Aggregator Backend...
echo.

REM Activate virtual environment
call venv\Scripts\activate.bat

REM Run the server
echo Server starting at http://localhost:8000
echo API Docs available at http://localhost:8000/docs
echo.
python -m app.main
