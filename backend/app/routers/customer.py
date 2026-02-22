from fastapi import APIRouter, Depends, HTTPException, status, Query
from motor.motor_asyncio import AsyncIOMotorDatabase
from typing import List
from bson import ObjectId
from app.database import get_database
from app.middleware.auth import get_current_customer
from app.schemas.ride import RideRequest, RideEstimate, RideResponse, RideCancel, RideRating, PaymentRequest
from app.services.ride_service import RideService
from app.schemas.support import SupportTicketCreate

router = APIRouter(prefix="/customer", tags=["Customer"])

def serialize_ride(ride: dict) -> dict:
    """Serialize ride document"""
    return {
        "id": str(ride["_id"]),
        "customer_id": str(ride["customer_id"]),
        "driver_id": str(ride["driver_id"]) if ride.get("driver_id") else None,
        "pickup_location": ride["pickup_location"],
        "dropoff_location": ride["dropoff_location"],
        "ride_type": ride["ride_type"],
        "status": ride["status"],
        "distance_km": ride.get("distance_km"),
        "duration_minutes": ride.get("duration_minutes"),
        "fare": ride.get("fare"),
        "otp": ride.get("otp") if ride["status"] in ["driver_assigned", "in_progress"] else None,
        "driver_info": {
            "name": ride.get("driver_info", {}).get("name"),
            "phone": ride.get("driver_info", {}).get("phone"),
            "rating": ride.get("driver_info", {}).get("rating")
        } if ride.get("driver_info") else None,
        "vehicle_info": {
            "make": ride.get("vehicle_info", {}).get("make"),
            "model": ride.get("vehicle_info", {}).get("model"),
            "color": ride.get("vehicle_info", {}).get("color"),
            "registration_number": ride.get("vehicle_info", {}).get("registration_number")
        } if ride.get("vehicle_info") else None,
        "created_at": ride["created_at"],
        "started_at": ride.get("started_at"),
        "completed_at": ride.get("completed_at")
    }

@router.post("/rides/estimate", response_model=RideEstimate)
async def get_ride_estimate(
    ride_request: RideRequest,
    current_user: dict = Depends(get_current_customer),
    db: "AsyncIOMotorDatabase" = Depends(get_database)  # type: ignore
):
    """Get fare estimate for a ride"""
    ride_service = RideService(db)
    estimate = await ride_service.create_ride_estimate(ride_request)
    return estimate

@router.post("/rides", response_model=RideResponse, status_code=status.HTTP_201_CREATED)
async def create_ride(
    ride_request: RideRequest,
    current_user: dict = Depends(get_current_customer),
    db: "AsyncIOMotorDatabase" = Depends(get_database)  # type: ignore
):
    """Create a new ride request"""
    ride_service = RideService(db)
    ride = await ride_service.create_ride(str(current_user["_id"]), ride_request)
    return serialize_ride(ride)

@router.post("/rides/demo", response_model=RideResponse, status_code=status.HTTP_201_CREATED)
async def create_demo_ride(
    ride_request: RideRequest,
    db: "AsyncIOMotorDatabase" = Depends(get_database)  # type: ignore
):
    """Create a demo ride request without authentication for testing"""
    from bson import ObjectId
    
    # Create a demo customer ID
    demo_customer_id = str(ObjectId())
    
    ride_service = RideService(db)
    ride = await ride_service.create_ride(demo_customer_id, ride_request)
    return serialize_ride(ride)

@router.get("/rides", response_model=List[RideResponse])
async def get_my_rides(
    limit: int = Query(30, ge=1, le=100),
    current_user: dict = Depends(get_current_customer),
    db: "AsyncIOMotorDatabase" = Depends(get_database)  # type: ignore
):
    """Get customer's ride history"""
    ride_service = RideService(db)
    rides = await ride_service.get_user_rides(str(current_user["_id"]), "customer", limit)
    return [serialize_ride(ride) for ride in rides]

@router.get("/rides/{ride_id}", response_model=RideResponse)
async def get_ride(
    ride_id: str,
    current_user: dict = Depends(get_current_customer),
    db: "AsyncIOMotorDatabase" = Depends(get_database)  # type: ignore
):
    """Get specific ride details"""
    ride_service = RideService(db)
    ride = await ride_service.get_ride_by_id(ride_id)
    
    if not ride:
        raise HTTPException(status_code=404, detail="Ride not found")
    
    # Ensure customer owns this ride
    if str(ride["customer_id"]) != str(current_user["_id"]):
        raise HTTPException(status_code=403, detail="Access denied")
    
    return serialize_ride(ride)

@router.post("/rides/{ride_id}/cancel")
async def cancel_ride(
    ride_id: str,
    cancel_data: RideCancel,
    current_user: dict = Depends(get_current_customer),
    db: "AsyncIOMotorDatabase" = Depends(get_database)  # type: ignore
):
    """Cancel a ride"""
    ride_service = RideService(db)
    
    try:
        ride = await ride_service.cancel_ride(ride_id, "customer", cancel_data.reason)
        return {"message": "Ride cancelled successfully", "ride": serialize_ride(ride)}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.post("/rides/{ride_id}/rate")
async def rate_ride(
    ride_id: str,
    rating_data: RideRating,
    current_user: dict = Depends(get_current_customer),
    db: "AsyncIOMotorDatabase" = Depends(get_database)  # type: ignore
):
    """Rate a completed ride"""
    ride_service = RideService(db)
    
    try:
        await ride_service.rate_ride(
            ride_id,
            rating_data.rating,
            rating_data.feedback,
            "customer"
        )
        return {"message": "Rating submitted successfully"}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.post("/rides/{ride_id}/pay")
async def pay_for_ride(
    ride_id: str,
    payment_request: PaymentRequest,
    current_user: dict = Depends(get_current_customer),
    db: "AsyncIOMotorDatabase" = Depends(get_database)  # type: ignore
):
    """Process payment for a completed ride"""
    ride_service = RideService(db)
    
    # Verify customer owns this ride
    ride = await ride_service.get_ride_by_id(ride_id)
    if not ride or str(ride["customer_id"]) != str(current_user["_id"]):
        raise HTTPException(status_code=403, detail="Access denied")
    
    try:
        result = await ride_service.process_payment(ride_id, payment_request)
        return result
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.get("/rides/{ride_id}/status")
async def get_ride_status(
    ride_id: str,
    current_user: dict = Depends(get_current_customer),
    db: "AsyncIOMotorDatabase" = Depends(get_database)  # type: ignore
):
    """Get real-time ride status updates"""
    ride_service = RideService(db)
    ride = await ride_service.get_ride_by_id(ride_id)
    
    if not ride:
        raise HTTPException(status_code=404, detail="Ride not found")
    
    # Ensure customer owns this ride
    if str(ride["customer_id"]) != str(current_user["_id"]):
        raise HTTPException(status_code=403, detail="Access denied")
    
    return {
        "status": ride["status"],
        "driver_info": ride.get("driver_info"),
        "vehicle_info": ride.get("vehicle_info"),
        "otp": ride.get("otp") if ride["status"] in ["driver_assigned", "in_progress"] else None,
        "estimated_arrival": "5-10 minutes" if ride["status"] == "driver_assigned" else None
    }

@router.get("/profile")
async def get_profile(current_user: dict = Depends(get_current_customer)):
    """Get customer profile"""
    return {
        "id": str(current_user["_id"]),
        "email": current_user["email"],
        "phone": current_user["phone"],
        "name": current_user["name"],
        "profile_picture": current_user.get("profile_picture"),
        "total_rides": current_user.get("total_rides", 0),
        "created_at": current_user["created_at"]
    }

# Support Tickets endpoints
@router.post("/support/tickets", status_code=status.HTTP_201_CREATED)
@router.post("/support/tickets", status_code=status.HTTP_201_CREATED)
async def create_support_ticket(
    ticket_data: SupportTicketCreate,
    current_user: dict = Depends(get_current_customer),
    db: "AsyncIOMotorDatabase" = Depends(get_database)  # type: ignore
):
    """Create a new support ticket"""
    from datetime import datetime
    
    ticket = {
        "customer_id": current_user["_id"],
        "customer_name": current_user["name"],
        "customer_phone": current_user["phone"],
        "subject": ticket_data.subject,
        "description": ticket_data.description,
        "category": ticket_data.category,
        "priority": ticket_data.priority,
        "status": "open",
        "created_at": datetime.utcnow(),
        "updated_at": datetime.utcnow()
    }
    
    result = await db.support_tickets.insert_one(ticket)
    ticket["_id"] = result.inserted_id
    
    return {
        "message": "Support ticket created successfully",
        "ticket_id": str(result.inserted_id),
        "ticket": {
            "id": str(ticket["_id"]),
            "subject": ticket["subject"],
            "status": ticket["status"],
            "created_at": ticket["created_at"]
        }
    }

@router.get("/support/tickets")
async def get_my_support_tickets(
    current_user: dict = Depends(get_current_customer),
    db: "AsyncIOMotorDatabase" = Depends(get_database)  # type: ignore
):
    """Get all support tickets for the current customer"""
    tickets_cursor = db.support_tickets.find({
        "customer_id": current_user["_id"]
    }).sort("created_at", -1)
    
    tickets = await tickets_cursor.to_list(length=100)
    
    return {
        "tickets": [
            {
                "id": str(t["_id"]),
                "subject": t["subject"],
                "description": t["description"],
                "category": t["category"],
                "priority": t["priority"],
                "status": t["status"],
                "action_taken": t.get("action_taken"),
                "investigation_notes": t.get("investigation_notes"),
                "resolved_at": t.get("resolved_at"),
                "created_at": t["created_at"],
                "updated_at": t.get("updated_at", t["created_at"])
            }
            for t in tickets
        ]
    }

@router.get("/support/tickets/{ticket_id}")
async def get_support_ticket(
    ticket_id: str,
    current_user: dict = Depends(get_current_customer),
    db: "AsyncIOMotorDatabase" = Depends(get_database)  # type: ignore
):
    """Get specific support ticket details"""
    ticket = await db.support_tickets.find_one({"_id": ObjectId(ticket_id)})
    
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")
    
    # Ensure customer owns this ticket
    if str(ticket["customer_id"]) != str(current_user["_id"]):
        raise HTTPException(status_code=403, detail="Access denied")
    
    return {
        "id": str(ticket["_id"]),
        "subject": ticket["subject"],
        "description": ticket["description"],
        "category": ticket["category"],
        "priority": ticket["priority"],
        "status": ticket["status"],
        "action_taken": ticket.get("action_taken"),
        "investigation_notes": ticket.get("investigation_notes"),
        "resolved_at": ticket.get("resolved_at"),
        "created_at": ticket["created_at"],
        "updated_at": ticket.get("updated_at", ticket["created_at"])
    }
