#!/bin/bash

echo "=== Setting up Driver License OCR Verification ==="
echo ""

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "ERROR: Python 3 is not installed"
    exit 1
fi

echo "Installing Python dependencies..."
pip3 install -r requirements.txt

echo ""
echo "Creating .env file from example..."
if [ ! -f .env ]; then
    cp .env.example .env
    echo ".env file created. Please edit it with your API keys."
else
    echo ".env already exists, skipping..."
fi

echo ""
echo "Creating uploads directory..."
mkdir -p uploads

echo ""
echo "=== Setup Complete! ==="
echo ""
echo "Next steps:"
echo "1. Edit .env file with your API keys (optional - mock mode works without them)"
echo "2. Run: python3 run.py"
echo "3. Visit: http://localhost:8003/docs"
echo ""
