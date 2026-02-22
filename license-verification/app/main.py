"""
FastAPI application for OCR verification service
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from .routers import ocr_router
from .config import LANGCHAIN_PROJECT
from .database import connect_to_mongo, close_mongo_connection


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan events"""
    # Startup
    await connect_to_mongo()
    yield
    # Shutdown
    await close_mongo_connection()


# Create FastAPI app
app = FastAPI(
    title="Driver License OCR Verification",
    description="OCR-based license verification using Azure OCR + LangChain",
    version="1.0.0",
    lifespan=lifespan
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify allowed origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(ocr_router)


@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "service": "Driver License OCR Verification",
        "version": "1.0.0",
        "langchain_project": LANGCHAIN_PROJECT,
        "endpoints": {
            "upload": "POST /driver/upload-license",
            "status": "GET /driver/ocr-status/{driver_id}",
            "reset": "DELETE /driver/reset-ocr/{driver_id}"
        }
    }


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy"}
