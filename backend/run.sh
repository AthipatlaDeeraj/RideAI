#!/bin/bash

echo "Starting Ride Aggregator Backend..."
echo ""

# Activate virtual environment
source venv/bin/activate

# Run the server
echo "Server starting at http://localhost:8000"
echo "API Docs available at http://localhost:8000/docs"
echo ""
python -m app.main
