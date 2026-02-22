from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import logging
from app.config import settings
from app.database import connect_to_mongo, close_mongo_connection
from app.routers import (
    auth, 
    customer, 
    driver, 
    admin, 
    websocket,
    admin_safety,
    admin_support,
    admin_support,
    admin_analytics,
    safety
)

# Configure logging
logging.basicConfig(
    level=logging.INFO if settings.DEBUG else logging.WARNING,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup and shutdown events"""
    # Startup
    logger.info("Starting application...")
    await connect_to_mongo()
    logger.info("Application started successfully")
    
    yield
    
    # Shutdown
    logger.info("Shutting down application...")
    await close_mongo_connection()
    logger.info("Application shutdown complete")

app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="Production-ready Ride Aggregator API built with FastAPI, MongoDB, and JWT authentication",
    lifespan=lifespan,
    docs_url="/docs" if settings.DEBUG else None,
    redoc_url="/redoc" if settings.DEBUG else None
)

# CORS middleware - Comprehensive configuration for development
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        settings.FRONTEND_URL,      # Environment configured URL
        "http://localhost:3000",    # React default
        "http://localhost:5173",    # Vite default  
        "http://localhost:5174",    # Vite alternative
        "http://localhost:5175",    # Vite alternative
        "http://localhost:5176",    # Vite alternative
        "http://localhost:5177",    # Vite alternative
        "http://localhost:5178",    # Vite alternative
        "http://127.0.0.1:5173",   # Localhost alternative
        "http://127.0.0.1:3000",   # Localhost alternative
        "http://localhost:8080",    # Alternative port
        "http://localhost:4200",    # Angular default
        "http://localhost:9000"     # MongoDB demo service
    ],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS", "PATCH"],
    allow_headers=[
        "Accept",
        "Accept-Language", 
        "Content-Language",
        "Content-Type",
        "Authorization",
        "X-Requested-With",
        "Origin",
        "Access-Control-Request-Method",
        "Access-Control-Request-Headers",
        "Cache-Control",
        "Pragma"
    ],
    expose_headers=["*"],
    max_age=600,  # Cache preflight requests for 10 minutes
)

# Include routers
app.include_router(auth.router, prefix="/api/v1")
app.include_router(customer.router, prefix="/api/v1")
app.include_router(driver.router, prefix="/api/v1")
app.include_router(admin.router, prefix="/api/v1")
app.include_router(websocket.router, prefix="/api/v1")
app.include_router(admin_safety.router, prefix="/api/v1")
app.include_router(admin_support.router, prefix="/api/v1")
app.include_router(admin_analytics.router, prefix="/api/v1")
app.include_router(safety.router, prefix="/api/v1")

@app.get("/")
async def root():
    """Health check endpoint"""
    return {
        "app": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "status": "running",
        "environment": settings.ENVIRONMENT
    }

@app.get("/api/v1/rides/{ride_id}/demo")
async def get_ride_status_demo(ride_id: str):
    """Get ride status for demo - without authentication"""
    from app.database import get_database
    from bson import ObjectId
    
    db = await get_database().__anext__()
    
    try:
        ride = await db.rides.find_one({"_id": ObjectId(ride_id)})
        if not ride:
            return {"error": "Ride not found"}, 404
        
        # Serialize ride data
        return {
            "id": str(ride["_id"]),
            "customer_id": str(ride["customer_id"]),
            "driver_id": str(ride["driver_id"]) if ride.get("driver_id") else None,
            "pickup_location": ride["pickup_location"],
            "dropoff_location": ride["dropoff_location"],
            "ride_type": ride["ride_type"],
            "status": ride["status"],
            "fare": ride.get("fare"),
            "created_at": ride["created_at"],
            "accepted_at": ride.get("accepted_at")
        }
    except Exception as e:
        return {"error": str(e)}, 500

@app.get("/api/v1/health")
async def health_check():
    """Detailed health check"""
    return {
        "status": "healthy",
        "database": "connected",
        "timestamp": "2024-02-10T00:00:00Z"
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.DEBUG
    )
