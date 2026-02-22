#!/bin/bash

echo "=================================="
echo "Ride Aggregator Backend Setup"
echo "=================================="
echo ""

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
    echo ""
fi

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Install dependencies
echo ""
echo "Installing dependencies..."
pip install --upgrade pip
pip install -r requirements.txt

# Create .env if it doesn't exist
if [ ! -f ".env" ]; then
    echo ""
    echo "Creating .env file from .env.example..."
    cp .env.example .env
    echo ""
    echo "⚠️  IMPORTANT: Edit the .env file and set your MongoDB URL and SECRET_KEY"
    echo ""
fi

echo ""
echo "=================================="
echo "Setup Complete!"
echo "=================================="
echo ""
echo "Next steps:"
echo "1. Make sure MongoDB is running"
echo "2. Edit .env file with your configuration"
echo "3. Run: python -m app.main"
echo "   OR: uvicorn app.main:app --reload"
echo ""
