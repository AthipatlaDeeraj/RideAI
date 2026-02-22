"""
Server startup script for AI Chatbot Backend
"""
import sys
import os

# Add project directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

if __name__ == "__main__":
    import uvicorn
    
    # Check if .env file exists
    env_file = os.path.join(os.path.dirname(__file__), '.env')
    if not os.path.exists(env_file):
        print("⚠️  WARNING: .env file not found!")
        print("Please copy .env.example to .env and configure your API keys")
        print("Example: cp .env.example .env")
        sys.exit(1)
    
    print("🚀 Starting AI Chatbot Backend...")
    print("📍 Server will be available at: http://localhost:8001")
    print("📖 API Documentation at: http://localhost:8001/docs")
    print()
    
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8001,
        reload=True,
        log_level="info"
    )
