"""
Run the OCR verification service
"""
import uvicorn
from app.config import SERVICE_PORT


if __name__ == "__main__":
    print("Starting Driver License OCR Verification Service...")
    print(f"Service will run on: http://localhost:{SERVICE_PORT}")
    print(f"API docs available at: http://localhost:{SERVICE_PORT}/docs")
    print(f"LangSmith tracing enabled for OCR explanations")
    print()
    
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=SERVICE_PORT,
        reload=False,  # Disable reload to prevent caching issues
        log_level="info"
    )
