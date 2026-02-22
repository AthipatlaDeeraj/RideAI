"""
Run the Safety Monitoring API Server
"""
import uvicorn

if __name__ == "__main__":
    print("🚀 Starting Driver Safety Monitoring API...")
    print("📍 Server: http://localhost:8002")
    print("📖 API Docs: http://localhost:8002/docs")
    print("🔄 Interactive API: http://localhost:8002/redoc")
    print()
    
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8002,
        reload=True,
        log_level="info"
    )
