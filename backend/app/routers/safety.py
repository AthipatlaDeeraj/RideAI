from fastapi import APIRouter, Depends, HTTPException, Body
from motor.motor_asyncio import AsyncIOMotorDatabase
from app.database import get_database
from app.middleware.auth import get_current_user
from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime
from bson import ObjectId

router = APIRouter(prefix="/safety", tags=["Safety"])

class SafetyReportRequest(BaseModel):
    type: str = Field(..., description="Type of incident (accident, harassment, driving_behavior, other)")
    description: str = Field(..., min_length=10)
    location: str = Field(..., description="Location where it happened")
    ride_id: Optional[str] = None
    severity: str = Field("medium", pattern="^(low|medium|high|critical)$")

@router.post("/report")
async def report_safety_incident(
    report: SafetyReportRequest,
    current_user: dict = Depends(get_current_user),
    db: "AsyncIOMotorDatabase" = Depends(get_database) # type: ignore
):
    """Report a safety incident"""
    
    incident = {
        "user_id": current_user["_id"],
        "user_name": current_user.get("name", "Unknown"),
        "user_phone": current_user.get("phone", ""),
        "type": report.type,
        "description": report.description,
        "location": report.location,
        "ride_id": ObjectId(report.ride_id) if report.ride_id else None,
        "severity": report.severity,
        "status": "reported",  # reported, investigating, resolved, closed
        "timestamp": datetime.utcnow(),
        "created_at": datetime.utcnow(),
        "updated_at": datetime.utcnow()
    }
    
    result = await db.safety_incidents.insert_one(incident)
    
    return {
        "message": "Safety incident reported successfully",
        "id": str(result.inserted_id),
        "status": "reported"
    }

@router.get("/my-reports")
async def get_my_reports(
    current_user: dict = Depends(get_current_user),
    db: "AsyncIOMotorDatabase" = Depends(get_database) # type: ignore
):
    """Get safety reports submitted by the current user"""
    cursor = db.safety_incidents.find({"user_id": current_user["_id"]}).sort("timestamp", -1)
    reports = await cursor.to_list(length=100)
    
    return [
        {
            "id": str(r["_id"]),
            "type": r["type"],
            "description": r["description"],
            "location": r["location"],
            "severity": r["severity"],
            "status": r["status"],
            "timestamp": r["timestamp"],
            "admin_reply": r.get("admin_reply"),
            "resolved_at": r.get("resolved_at")
        }
        for r in reports
    ]
