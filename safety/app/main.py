"""
Driver Safety Monitoring FastAPI Application
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .routers import safety, support
from .services.knowledge_base import get_knowledge_base

app = FastAPI(
    title="Driver Safety Monitoring API",
    description="Real-time driver safety monitoring with rash driving detection and phone usage detection",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

from fastapi.middleware.cors import CORSMiddleware
 

# Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(safety.router)
app.include_router(support.router)


@app.on_event("startup")
async def startup_event():
    """Initialize services on startup"""
    kb = get_knowledge_base()
    stats = kb.get_stats()
    print(f"✅ Knowledge Base initialized: {stats['total_documents']} documents loaded")


@app.get("/")
async def root():
    """Root endpoint with API information"""
    return {
        "service": "Driver Safety Monitoring API",
        "version": "1.0.0",
        "status": "operational",
        "endpoints": {
            "rash_driving_report": "POST /safety/rash-report",
            "phone_usage_detection": "POST /safety/phone-usage",
            "driver_status": "GET /safety/driver/{driver_id}/status",
            "reset_warnings": "POST /safety/driver/{driver_id}/reset-warnings",
            "ai_support_chat": "POST /support/chat",
            "knowledge_base_stats": "GET /support/knowledge-base/stats",
            "support_categories": "GET /support/categories"
        },
        "documentation": "/docs"
    }


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "service": "safety-monitoring"
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8002)
