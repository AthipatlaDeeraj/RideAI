#!/bin/bash

echo "========================================"
echo "Stopping Ride Aggregator Services"
echo "========================================"
echo ""

# Ports to check
PORTS=(5174 8000 8001 8002 8003 8004 8005 9000 27017)

echo "Checking ports: ${PORTS[*]}..."

for PORT in "${PORTS[@]}"; do
    PID=$(lsof -ti :$PORT)
    if [ -n "$PID" ]; then
        echo "  - Port $PORT: Killing PID $PID..."
        kill -9 $PID
    else
        echo "  - Port $PORT: Free"
    fi
done

echo ""
echo "========================================"
echo "Cleanup complete!"
echo "========================================"
