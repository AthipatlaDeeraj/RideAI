@echo off
echo ========================================
echo Starting Ride Aggregator Services
echo ========================================
echo.

echo [1/8] Starting Safety Module (Port 8002)...
start "Safety Server" cmd /k "cd safety && python run.py"
timeout /t 2 /nobreak >nul

echo [2/8] Starting OCR License Verification (Port 8003)...
start "OCR Service" cmd /k "cd license-verification && python run.py"
timeout /t 2 /nobreak >nul

echo [3/8] Starting Voice AI Companion (Port 8004)...
start "Voice AI Companion" cmd /k "cd voice_ai_companion && python run.py"
timeout /t 2 /nobreak >nul

echo [4/8] Starting Dynamic Fare Server (Port 8005)...
start "Dynamic Fare Server" cmd /k "cd Dynamic-Fare_zip && python -m Dynamic-Fare.server"
timeout /t 2 /nobreak >nul

echo [5/8] Starting Backend Server (Port 8000)...
start "Backend Server" cmd /k "cd backend && python run_server.py"
timeout /t 2 /nobreak >nul

echo [6/8] Starting Chatbot Server (Port 8001)...
start "Chatbot Server" cmd /k "cd chatbot-backend && python run.py"
timeout /t 2 /nobreak >nul

echo [7/8] Starting MongoDB Demo Server (Port 9000)...
start "MongoDB Demo Server" cmd /k "cd backend && python mongo_demo_server.py"
timeout /t 2 /nobreak >nul

echo [8/8] Starting Frontend (Port 5173)...
start "Frontend" cmd /k "npm run dev"
timeout /t 2 /nobreak >nul

echo.
echo ========================================
echo All servers started successfully!
echo ========================================
echo.
echo Services running:
echo   - Frontend:           http://localhost:5173
echo   - Backend:            http://localhost:8000
echo   - Chatbot:            http://localhost:8001
echo   - Safety Module:      http://localhost:8002
echo   - OCR Service:        http://localhost:8003
echo   - Voice AI Companion: http://localhost:8004
echo   - Dynamic Fare:       http://localhost:8005
echo   - Demo Server:        http://localhost:9000
echo   - MongoDB:            localhost:27017
echo.
echo Press any key to exit...
pause >nul
