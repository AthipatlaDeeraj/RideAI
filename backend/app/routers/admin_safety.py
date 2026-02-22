from fastapi import APIRouter, Depends, HTTPException, Query, Body
from motor.motor_asyncio import AsyncIOMotorDatabase
from typing import List, Optional, Dict, Any
from bson import ObjectId
from datetime import datetime
from app.database import get_database
from app.middleware.auth import get_current_admin
from app.schemas.admin import (
    SafetyIncidentResponse, 
    SafetyIncidentUpdate,
    IncidentCounts,
    SafetyDashboardResponse
)

router = APIRouter(prefix="/admin/safety", tags=["Admin Safety"])

@router.get("/incidents", response_model=SafetyDashboardResponse)
async def get_safety_incidents(
    severity: Optional[str] = Query(None, regex="^(critical|high|medium|low)$"),
    current_user: dict = Depends(get_current_admin),
    db: AsyncIOMotorDatabase = Depends(get_database)
):
    """Get all safety incidents with optional severity filtering"""
    match_query = {}
    if severity:
        match_query["severity"] = severity

    # Get incidents
    cursor = db.safety_incidents.find(match_query).sort("created_at", -1)
    incidents = await cursor.to_list(length=100)
    
    # Format incidents for response
    formatted_incidents = []
    for inc in incidents:
        formatted_incidents.append({
            "id": str(inc["_id"]),
            "type": inc["type"],
            "severity": inc["severity"],
            "description": inc["description"],
            "status": inc.get("status", "reported"),
            "location": inc.get("location"),
            "ride_id": inc.get("ride_id"),
            "driver_id": inc.get("driver_id"),
            "customer_id": inc.get("customer_id"),
            "created_at": inc.get("created_at"),
            "updated_at": inc.get("updated_at"),
            "action_taken": inc.get("action_taken"),
            "notes": inc.get("notes")
        })

    # Calculate counts
    total = await db.safety_incidents.count_documents({})
    critical = await db.safety_incidents.count_documents({"severity": "critical"})
    investigating = await db.safety_incidents.count_documents({"status": "investigating"})
    resolved = await db.safety_incidents.count_documents({"status": "resolved"})
    
    return {
        "counts": {
            "total": total,
            "critical": critical,
            "investigating": investigating,
            "resolved": resolved
        },
        "incidents": formatted_incidents
    }

@router.put("/incidents/{incident_id}/status")
async def update_incident_status(
    incident_id: str,
    status: str = Query(..., regex="^(reported|investigating|resolved|closed)$"),
    current_user: dict = Depends(get_current_admin),
    db: AsyncIOMotorDatabase = Depends(get_database)
):
    """Update incident status"""
    result = await db.safety_incidents.update_one(
        {"_id": ObjectId(incident_id)},
        {
            "$set": {
                "status": status,
                "updated_at": datetime.utcnow()
            }
        }
    )
    
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Incident not found")
        
    return {"message": "Incident status updated successfully"}

@router.delete("/incidents/{incident_id}")
async def delete_incident(
    incident_id: str,
    current_user: dict = Depends(get_current_admin),
    db: AsyncIOMotorDatabase = Depends(get_database)
):
    """Delete a safety incident"""
    result = await db.safety_incidents.delete_one({"_id": ObjectId(incident_id)})
    
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Incident not found")
        
    return {"message": "Incident deleted successfully"}
