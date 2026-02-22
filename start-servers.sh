#!/bin/bash

echo "========================================"
echo "Starting Ride Aggregator Services"
echo "========================================"
echo ""

# Function to run a command in a new terminal tab/window
run_in_new_tab() {
    local title="$1"
    local command="$2"
    
    # Escape double quotes for AppleScript: " becomes \"
    local safe_command="${command//\"/\\\"}"
    
    osascript -e "tell application \"Terminal\" to do script \"echo 'Starting $title...'; $safe_command\"" > /dev/null
}


echo "[0/8] Starting MongoDB (Port 27017)..."
mkdir -p data/db
mongod --dbpath "$(pwd)/data/db" --bind_ip 127.0.0.1 --fork --logpath "$(pwd)/data/mongod.log"
echo "MongoDB started."

echo "[1/8] Starting Safety Module (Port 8002)..."
run_in_new_tab "Safety Server" "cd \"$(pwd)/safety\" && python run.py"

echo "[2/8] Starting OCR License Verification (Port 8003)..."
run_in_new_tab "OCR Service" "cd \"$(pwd)/license-verification\" && python run.py"

echo "[3/8] Starting Voice AI Companion (Port 8004)..."
run_in_new_tab "Voice AI Companion" "cd \"$(pwd)/voice_ai_companion\" && python run.py"

echo "[4/8] Starting Dynamic Fare Server (Port 8005)..."
run_in_new_tab "Dynamic Fare Server" "cd \"$(pwd)/Dynamic-Fare_zip\" && python -m Dynamic-Fare.server"

echo "[5/8] Starting Backend Server (Port 8000)..."
run_in_new_tab "Backend Server" "cd \"$(pwd)/backend\" && python run_server.py"

echo "[6/8] Starting Chatbot Server (Port 8001)..."
run_in_new_tab "Chatbot Server" "cd \"$(pwd)/chatbot-backend\" && python run.py"

echo "[7/8] Starting MongoDB Demo Server (Port 9000)..."
run_in_new_tab "MongoDB Demo Server" "cd \"$(pwd)/backend\" && python mongo_demo_server.py"

echo "[8/8] Starting Frontend (Port 5174)..."
run_in_new_tab "Frontend" "cd \"$(pwd)\" && npm run dev"

echo ""
echo "========================================"
echo "All start commands issued!"
echo "========================================"
echo "Please check the opened terminal windows for status."
echo ""
echo "Services expected on:"
echo "  - Frontend:           http://localhost:5173"
echo "  - Backend:            http://localhost:8000"
echo "  - Chatbot:            http://localhost:8001"
echo "  - Safety Module:      http://localhost:8002"
echo "  - OCR Service:        http://localhost:8003"
echo "  - Voice AI Companion: http://localhost:8004"
echo "  - Dynamic Fare:       http://localhost:8005"
echo "  - Demo Server:        http://localhost:9000"
echo "  - MongoDB:            localhost:27017"
