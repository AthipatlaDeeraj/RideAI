"""FastAPI server for Dynamic-Fare pricing engine."""

import json
import os
import sys
from pathlib import Path
from typing import Any, Dict

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

# Load environment variables from .env file
try:
    from dotenv import load_dotenv
    # Fix: Load .env from current directory (Dynamic-Fare_zip/Dynamic-Fare/.env)
    env_file = Path(__file__).parent / ".env"
    if env_file.exists():
        load_dotenv(env_file)
        print(f"✓ Loaded environment from {env_file}")
    else:
        print(f"⚠ .env file not found at {env_file}, using system environment variables")
except ImportError:
    print("⚠ python-dotenv not installed, using system environment variables")

# Add parent directory to path for package imports
sys.path.insert(0, str(Path(__file__).parent.parent))

# Import the main function from the Dynamic-Fare package
import importlib
fare_module = importlib.import_module("Dynamic-Fare.fare_explainer")
generate_fare_explanation = fare_module.generate_fare_explanation


app = FastAPI(
    title="Dynamic-Fare API",
    description="Real-time dynamic pricing with AI-powered explanations",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class PricingRequest(BaseModel):
    """Request model for fare calculation."""
    base_fare: float
    distance_km: float
    distance_charge: float
    time_minutes: float
    time_charge: float
    surge_multiplier: float
    demand_supply_ratio: float
    final_fare: float
    ride_type: str
    city: str
    pickup_lat: float
    pickup_lng: float
    drop_lat: float
    drop_lng: float

    class Config:
        json_schema_extra = {
            "example": {
                "base_fare": 80,
                "distance_km": 8,
                "distance_charge": 120,
                "time_minutes": 15,
                "time_charge": 40,
                "surge_multiplier": 1.5,
                "demand_supply_ratio": 2.1,
                "final_fare": 360,
                "ride_type": "car",
                "city": "Hyderabad",
                "pickup_lat": 17.385,
                "pickup_lng": 78.486,
                "drop_lat": 17.450,
                "drop_lng": 78.380
            }
        }


@app.get("/")
async def root():
    """Health check endpoint."""
    return {
        "service": "Dynamic-Fare API",
        "status": "running",
        "version": "1.0.0"
    }


@app.get("/health")
async def health():
    """Detailed health check."""
    return {
        "status": "healthy",
        "service": "dynamic-fare",
        "timestamp": "2026-02-15"
    }


@app.post("/api/fare/explain")
async def explain_fare(request: PricingRequest):
    """
    Calculate dynamic fare and generate AI-powered explanation.
    
    This endpoint:
    - Fetches real-time traffic data from Azure Maps
    - Fetches current weather conditions
    - Applies traffic and weather multipliers
    - Retrieves relevant pricing policies
    - Generates natural language explanation using LLM
    """
    try:
        pricing_json = request.model_dump()
        result = await generate_fare_explanation(pricing_json, use_rag=True)
        return result
    except Exception as e:
        print("FULL ERROR:", repr(e))
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/fare/explain/no-rag")
async def explain_fare_no_rag(request: PricingRequest):
    """
    Calculate dynamic fare without policy retrieval (faster, no RAG).
    """
    try:
        pricing_json = request.model_dump()
        result = await generate_fare_explanation(pricing_json, use_rag=False)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8005)
