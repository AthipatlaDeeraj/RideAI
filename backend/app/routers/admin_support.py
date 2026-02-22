from fastapi import APIRouter, Depends, HTTPException, Query, Body
from motor.motor_asyncio import AsyncIOMotorDatabase
from typing import List, Optional, Dict, Any
from bson import ObjectId
from datetime import datetime
from app.database import get_database
from app.middleware.auth import get_current_admin
from app.schemas.admin import (
    SupportTicketResponse,
    TicketMessage,
    SupportDashboardResponse,
    SupportTicketReply
)

router = APIRouter(prefix="/admin/support", tags=["Admin Support"])

@router.get("/tickets", response_model=SupportDashboardResponse)
async def get_support_tickets(
    status: Optional[str] = Query(None, regex="^(open|in-progress|resolved)$"),
    current_user: dict = Depends(get_current_admin),
    db: AsyncIOMotorDatabase = Depends(get_database)
):
    """Get all support tickets with optional status filtering"""
    match_query = {}
    if status:
        match_query["status"] = status

    # Get tickets
    cursor = db.support_tickets.find(match_query).sort("created_at", -1)
    tickets = await cursor.to_list(length=100)
    
    # Format tickets
    formatted_tickets = []
    for t in tickets:
        # Get user name
        user_name = "Unknown User"
        if t.get("user_id"):
            try:
                user = await db.users.find_one({"_id": ObjectId(t["user_id"])})
                if user:
                    user_name = user.get("name", "Unknown")
            except:
                pass
                
        formatted_tickets.append({
            "id": str(t["_id"]),
            "subject": t["subject"],
            "description": t["description"],
            "priority": t.get("priority", "medium"),
            "status": t.get("status", "open"),
            "user_id": t["user_id"],
            "user_type": t.get("user_type", "customer"),
            "created_at": t.get("created_at"),
            "updated_at": t.get("updated_at"),
            "messages": t.get("messages", []),
            "user_name": user_name
        })

    # Calculate counts
    total = await db.support_tickets.count_documents({})
    open_tickets = await db.support_tickets.count_documents({"status": "open"})
    in_progress = await db.support_tickets.count_documents({"status": "in-progress"})
    resolved = await db.support_tickets.count_documents({"status": "resolved"})
    
    return {
        "counts": {
            "total": total,
            "open": open_tickets,
            "in_progress": in_progress,
            "resolved": resolved
        },
        "tickets": formatted_tickets
    }

@router.put("/tickets/{ticket_id}/status")
async def update_ticket_status(
    ticket_id: str,
    status: str = Query(..., regex="^(open|in-progress|resolved)$"),
    current_user: dict = Depends(get_current_admin),
    db: AsyncIOMotorDatabase = Depends(get_database)
):
    """Update ticket status"""
    result = await db.support_tickets.update_one(
        {"_id": ObjectId(ticket_id)},
        {
            "$set": {
                "status": status,
                "updated_at": datetime.utcnow()
            }
        }
    )
    
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Ticket not found")
        
    return {"message": "Ticket status updated successfully"}

@router.put("/tickets/{ticket_id}/priority")
async def update_ticket_priority(
    ticket_id: str,
    priority: str = Query(..., regex="^(high|medium|low)$"),
    current_user: dict = Depends(get_current_admin),
    db: AsyncIOMotorDatabase = Depends(get_database)
):
    """Update ticket priority"""
    result = await db.support_tickets.update_one(
        {"_id": ObjectId(ticket_id)},
        {
            "$set": {
                "priority": priority,
                "updated_at": datetime.utcnow()
            }
        }
    )
    
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Ticket not found")
        
    return {"message": "Ticket priority updated successfully"}

@router.post("/tickets/{ticket_id}/reply")
async def reply_to_ticket(
    ticket_id: str,
    reply: SupportTicketReply,
    current_user: dict = Depends(get_current_admin),
    db: AsyncIOMotorDatabase = Depends(get_database)
):
    """Reply to a support ticket"""
    # Create message object
    message = {
        "sender": current_user.get("name", "Admin"),
        "sender_type": "admin",
        "text": reply.message,
        "time": datetime.utcnow().isoformat()
    }
    
    # Update ticket
    result = await db.support_tickets.update_one(
        {"_id": ObjectId(ticket_id)},
        {
            "$push": {"messages": message},
            "$set": {
                "status": "in-progress",  # Auto-update status on reply
                "updated_at": datetime.utcnow()
            }
        }
    )
    
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Ticket not found")
        
    return {"message": "Reply sent successfully"}

@router.delete("/tickets/{ticket_id}")
async def delete_ticket(
    ticket_id: str,
    current_user: dict = Depends(get_current_admin),
    db: AsyncIOMotorDatabase = Depends(get_database)
):
    """Delete a support ticket"""
    result = await db.support_tickets.delete_one({"_id": ObjectId(ticket_id)})
    
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Ticket not found")
        
    return {"message": "Ticket deleted successfully"}
