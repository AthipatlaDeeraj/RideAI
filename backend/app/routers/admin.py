from fastapi import APIRouter, Depends, HTTPException, Query, Body
from motor.motor_asyncio import AsyncIOMotorDatabase
from typing import List, Optional, Dict, Any
from bson import ObjectId
from datetime import datetime, timedelta
from app.database import get_database
from app.middleware.auth import get_current_admin
from app.config import settings
from app.utils.security import get_password_hash
from pydantic import BaseModel, Field

router = APIRouter(prefix="/admin", tags=["Admin"])

# Pydantic models for request bodies
class CreateUserRequest(BaseModel):
    name: str = Field(..., min_length=2, max_length=100)
    phone: str = Field(..., min_length=10, max_length=15)
    email: Optional[str] = None
    role: str = Field(..., pattern="^(customer|driver|admin)$")
    password: Optional[str] = Field(None, min_length=6)

@router.get("/dashboard/stats")
async def get_dashboard_stats(
    current_user: dict = Depends(get_current_admin),
    db: "AsyncIOMotorDatabase" = Depends(get_database)  # type: ignore
):
    """Get real-time dashboard statistics"""
    # Active rides count
    active_rides = await db.rides.count_documents(
        {"status": {"$in": ["searching_driver", "driver_assigned", "in_progress"]}}
    )
    
    # Active drivers (online)
    active_drivers = await db.users.count_documents({"role": "driver", "status": "online"})
    
    # Active customers (logged in today)
    today = datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)
    active_customers = await db.users.count_documents({
        "role": "customer",
        "last_login": {"$gte": today}
    })
    
    # Today's revenue
    today_revenue_pipeline = [
        {
            "$match": {
                "status": "completed",
                "completed_at": {"$gte": today}
            }
        },
        {
            "$group": {
                "_id": None,
                "total": {"$sum": "$fare"}
            }
        }
    ]
    cursor = db.rides.aggregate(today_revenue_pipeline)
    revenue_result = await cursor.to_list(length=1)
    revenue_today = revenue_result[0]["total"] if revenue_result else 0
    
    return {
        "active_rides": active_rides,
        "active_drivers": active_drivers,
        "active_customers": active_customers,
        "revenue_today": round(revenue_today, 2)
    }

@router.get("/monitor/live")
async def get_live_monitor_data(
    current_user: dict = Depends(get_current_admin),
    db: "AsyncIOMotorDatabase" = Depends(get_database)  # type: ignore
):
    """Get live monitor data for active rides and drivers"""
    # Fetch active rides
    active_rides_cursor = db.rides.aggregate([
        {"$match": {"status": {"$in": ["searching_driver", "driver_assigned", "in_progress"]}}},
        {"$lookup": {
            "from": "users",
            "localField": "customer_id",
            "foreignField": "_id",
            "as": "customer"
        }},
        {"$unwind": {"path": "$customer", "preserveNullAndEmptyArrays": True}},
        {"$lookup": {
            "from": "users",
            "localField": "driver_id",
            "foreignField": "_id",
            "as": "driver"
        }},
        {"$unwind": {"path": "$driver", "preserveNullAndEmptyArrays": True}},
        {"$sort": {"created_at": -1}}
    ])
    
    active_rides = []
    async for ride in active_rides_cursor:
        active_rides.append({
            "id": str(ride["_id"]),
            "status": ride["status"],
            "pickup_address": ride.get("pickup_location", {}).get("address", "Unknown"),
            "dropoff_address": ride.get("dropoff_location", {}).get("address", "Unknown"),
            "fare": ride.get("fare"),
            "created_at": ride["created_at"],
            "customer": {
                "name": ride.get("customer", {}).get("name", "Unknown"),
                "phone": ride.get("customer", {}).get("phone", "")
            } if ride.get("customer") else None,
            "driver": {
                "name": ride.get("driver", {}).get("name"),
                "phone": ride.get("driver", {}).get("phone")
            } if ride.get("driver") else None
        })

    # Fetch recent completed rides
    completed_rides_cursor = db.rides.aggregate([
        {"$match": {"status": "completed"}},
        {"$lookup": {
            "from": "users",
            "localField": "customer_id",
            "foreignField": "_id",
            "as": "customer"
        }},
        {"$unwind": {"path": "$customer", "preserveNullAndEmptyArrays": True}},
        {"$lookup": {
            "from": "users",
            "localField": "driver_id",
            "foreignField": "_id",
            "as": "driver"
        }},
        {"$unwind": {"path": "$driver", "preserveNullAndEmptyArrays": True}},
        {"$sort": {"completed_at": -1}},
        {"$limit": 50}
    ])
    
    completed_rides = []
    async for ride in completed_rides_cursor:
        completed_rides.append({
            "id": str(ride["_id"]),
            "status": ride["status"],
            "pickup_address": ride.get("pickup_location", {}).get("address", "Unknown"),
            "dropoff_address": ride.get("dropoff_location", {}).get("address", "Unknown"),
            "fare": ride.get("fare"),
            "created_at": ride["created_at"],
            "completed_at": ride.get("completed_at"),
            "customer": {"name": ride.get("customer", {}).get("name", "Unknown"), "phone": ride.get("customer", {}).get("phone", "")} if ride.get("customer") else None,
            "driver": {"name": ride.get("driver", {}).get("name"), "phone": ride.get("driver", {}).get("phone")} if ride.get("driver") else None
        })

    # Fetch recent cancelled rides
    cancelled_rides_cursor = db.rides.aggregate([
        {"$match": {"status": "cancelled"}},
        {"$lookup": {
            "from": "users",
            "localField": "customer_id",
            "foreignField": "_id",
            "as": "customer"
        }},
        {"$unwind": {"path": "$customer", "preserveNullAndEmptyArrays": True}},
        {"$sort": {"created_at": -1}},
        {"$limit": 50}
    ])
    
    cancelled_rides = []
    async for ride in cancelled_rides_cursor:
        cancelled_rides.append({
            "id": str(ride["_id"]),
            "status": ride["status"],
            "pickup_address": ride.get("pickup_location", {}).get("address", "Unknown"),
            "dropoff_address": ride.get("dropoff_location", {}).get("address", "Unknown"),
            "fare": ride.get("fare"),
            "created_at": ride["created_at"],
            "customer": {"name": ride.get("customer", {}).get("name", "Unknown"), "phone": ride.get("customer", {}).get("phone", "")} if ride.get("customer") else None
        })

    # Statistics
    stats = {
        "total_rides": await db.rides.count_documents({}),
        "completed_rides": await db.rides.count_documents({"status": "completed"}),
        "cancelled_rides": await db.rides.count_documents({"status": "cancelled"}),
        "in_progress_rides": await db.rides.count_documents({"status": "in_progress"}),
        "searching_rides": await db.rides.count_documents({"status": "searching_driver"}),
        "assigned_rides": await db.rides.count_documents({"status": "driver_assigned"}),
        "total_drivers": await db.users.count_documents({"role": "driver"}),
        "verified_drivers": await db.users.count_documents({"role": "driver", "is_verified": True}),
        "online_drivers": await db.users.count_documents({"role": "driver", "status": "online"}),
        "on_ride_drivers": await db.users.count_documents({"role": "driver", "status": "on_ride"}),
        "offline_drivers": await db.users.count_documents({"role": "driver", "status": {"$in": ["offline", None]}}),
        "total_customers": await db.users.count_documents({"role": "customer"}),
    }
    
    # Total revenue
    revenue_pipeline = [
        {"$match": {"status": "completed"}},
        {"$group": {"_id": None, "total": {"$sum": "$fare"}}}
    ]
    revenue_cursor = db.rides.aggregate(revenue_pipeline)
    revenue_list = await revenue_cursor.to_list(length=1)
    stats["total_revenue"] = round(revenue_list[0]["total"], 2) if revenue_list else 0
    
    # Today's revenue
    today = datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)
    today_revenue_pipeline = [
        {"$match": {"status": "completed", "completed_at": {"$gte": today}}},
        {"$group": {"_id": None, "total": {"$sum": "$fare"}, "count": {"$sum": 1}}}
    ]
    today_cursor = db.rides.aggregate(today_revenue_pipeline)
    today_list = await today_cursor.to_list(length=1)
    if today_list:
        stats["today_revenue"] = round(today_list[0]["total"], 2)
        stats["today_rides"] = today_list[0]["count"]
    else:
        stats["today_revenue"] = 0
        stats["today_rides"] = 0
    
    # Average fare
    if stats["completed_rides"] > 0:
        stats["average_fare"] = round(stats["total_revenue"] / stats["completed_rides"], 2)
    else:
        stats["average_fare"] = 0

    return {
        "active_rides": active_rides,
        "completed_rides": completed_rides,
        "cancelled_rides": cancelled_rides,
        "stats": stats
    }

@router.get("/users")
async def get_all_users(
    role: Optional[str] = Query(None, regex="^(customer|driver|admin)$"),
    search: Optional[str] = None,
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    current_user: dict = Depends(get_current_admin),
    db: "AsyncIOMotorDatabase" = Depends(get_database)  # type: ignore
):
    """Get all users with filtering and pagination"""
    query: Dict[str, Any] = {}
    
    if role:
        query["role"] = role
    
    if search:
        query["$or"] = [
            {"name": {"$regex": search, "$options": "i"}},
            {"phone": {"$regex": search, "$options": "i"}}
        ]
    
    total = await db.users.count_documents(query)
    users = await db.users.find(query).skip(skip).limit(limit).to_list(length=limit)
    
    return {
        "total": total,
        "users": [
            {
                "id": str(u["_id"]),
                "name": u["name"],
                "phone": u["phone"],
                "role": u["role"],
                "is_active": u.get("is_active", True),
                "is_verified": u.get("is_verified", True),
                "total_rides": u.get("total_rides", 0),
                "rating": u.get("rating"),
                "profile_picture": u.get("profile_picture"),
                "driving_license": u.get("driving_license"),
                "created_at": u.get("created_at")
            }
            for u in users
        ]
    }

@router.put("/users/{user_id}/status")
async def update_user_status(
    user_id: str,
    is_active: bool,
    current_user: dict = Depends(get_current_admin),
    db: "AsyncIOMotorDatabase" = Depends(get_database)  # type: ignore
):
    """Activate or deactivate a user"""
    result = await db.users.update_one(
        {"_id": ObjectId(user_id)},
        {"$set": {"is_active": is_active, "updated_at": datetime.utcnow()}}
    )
    
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="User not found")
    
    return {"message": f"User {'activated' if is_active else 'deactivated'} successfully"}

@router.post("/users")
async def create_user(
    user_data: CreateUserRequest,
    current_user: dict = Depends(get_current_admin),
    db: "AsyncIOMotorDatabase" = Depends(get_database)  # type: ignore
):
    """Create a new user (customer, driver, or admin)"""
    # Check if phone already exists
    existing_user = await db.users.find_one({"phone": user_data.phone})
    if existing_user:
        raise HTTPException(status_code=400, detail="Phone number already registered")
    
    # Check if email already exists (if provided)
    if user_data.email:
        existing_email = await db.users.find_one({"email": user_data.email})
        if existing_email:
            raise HTTPException(status_code=400, detail="Email already registered")
    
    # Create user document
    new_user = {
        "name": user_data.name,
        "phone": user_data.phone,
        "email": user_data.email,
        "role": user_data.role,
        "is_active": True,
        "is_verified": user_data.role == "customer",  # Customers auto-verified, drivers need verification
        "created_at": datetime.utcnow(),
        "updated_at": datetime.utcnow(),
        "total_rides": 0,
        "rating": None,
    }
    
    # Add password hash if provided
    if user_data.password:
        new_user["password"] = get_password_hash(user_data.password)
    else:
        # Generate a default password from phone number
        new_user["password"] = get_password_hash(user_data.phone[-6:])
    
    # Insert into database
    result = await db.users.insert_one(new_user)
    
    return {
        "message": f"{user_data.role.capitalize()} created successfully",
        "user_id": str(result.inserted_id),
        "name": user_data.name,
        "phone": user_data.phone,
        "role": user_data.role
    }

@router.delete("/users/{user_id}")
async def delete_user(
    user_id: str,
    current_user: dict = Depends(get_current_admin),
    db: "AsyncIOMotorDatabase" = Depends(get_database)  # type: ignore
):
    """Delete a user (admin only)"""
    # Prevent deleting yourself
    if str(current_user["_id"]) == user_id:
        raise HTTPException(status_code=400, detail="Cannot delete your own account")
    
    # Delete user
    result = await db.users.delete_one({"_id": ObjectId(user_id)})
    
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="User not found")
    
    return {"message": "User deleted successfully"}

@router.get("/drivers/verification")
async def get_drivers_pending_verification(
    status: Optional[str] = Query(None, regex="^(pending|verified|rejected)$"),
    current_user: dict = Depends(get_current_admin),
    db: "AsyncIOMotorDatabase" = Depends(get_database)  # type: ignore
):
    """Get drivers with pending verification"""
    # Build base match for drivers
    match_conditions: Dict[str, Any] = {"role": "driver"}
    
    # Add status filtering based on is_verified field
    if status == "pending":
        match_conditions["is_verified"] = False
    elif status == "verified":
        match_conditions["is_verified"] = True
    elif status == "rejected":
        match_conditions["is_verified"] = False
        match_conditions["rejection_reason"] = {"$exists": True}
    
    pipeline = [
        {
            "$match": match_conditions
        },
        {
            "$lookup": {
                "from": "vehicles",
                "localField": "_id",
                "foreignField": "driver_id",
                "as": "vehicles"
            }
        }
    ]
    
    cursor = db.users.aggregate(pipeline)
    drivers = await cursor.to_list(length=100)
    
    return {
        "drivers": [
            {
                "id": str(d["_id"]),
                "name": d["name"],
                "phone": d["phone"],
                "driving_license": d.get("driving_license"),
                "is_verified": d.get("is_verified", False),
                "total_rides": d.get("total_rides", 0),
                "rating": d.get("rating"),
                "profile_picture": d.get("profile_picture"),
                "created_at": d.get("created_at"),
                "rejection_reason": d.get("rejection_reason"),
                "ocr_status": d.get("ocr_status"),
                "ocr_confidence": d.get("ocr_confidence"),
                "vehicles": [
                    {
                        "id": str(v["_id"]),
                        "type": v["vehicle_type"],
                        "registration_number": v["registration_number"],
                        "is_verified": v.get("is_verified", False),
                        "documents": v.get("documents", {}),
                        "created_at": v.get("created_at")
                    }
                    for v in d.get("vehicles", [])
                ]
            }
            for d in drivers
        ]
    }

@router.put("/drivers/{driver_id}/verify")
async def verify_driver_account(
    driver_id: str,
    is_verified: bool = Query(...),
    rejection_reason: Optional[str] = Query(None),
    current_user: dict = Depends(get_current_admin),
    db: "AsyncIOMotorDatabase" = Depends(get_database)  # type: ignore
):
    """
    Approve or reject driver account.
    Driver must be verified before they can accept rides.
    """
    driver = await db.users.find_one({"_id": ObjectId(driver_id), "role": "driver"})
    if not driver:
        raise HTTPException(status_code=404, detail="Driver not found")
    
    update_data = {
        "is_verified": is_verified,
        "verified_at": datetime.utcnow() if is_verified else None,
        "updated_at": datetime.utcnow()
    }
    
    if is_verified:
        # Approving: clear rejection reason completely
        await db.users.update_one(
            {"_id": ObjectId(driver_id)},
            {
                "$set": update_data,
                "$unset": {"rejection_reason": ""}
            }
        )
    elif rejection_reason and rejection_reason.strip():
        # Rejecting with a reason: set rejection_reason
        update_data["rejection_reason"] = rejection_reason.strip()
        await db.users.update_one(
            {"_id": ObjectId(driver_id)},
            {"$set": update_data}
        )
    else:
        # Revoking (no reason provided): set to pending without rejection_reason
        # Use $unset to completely remove the rejection_reason field
        await db.users.update_one(
            {"_id": ObjectId(driver_id)},
            {
                "$set": update_data,
                "$unset": {"rejection_reason": ""}
            }
        )
    
    # Also verify driver's vehicle if approving
    if is_verified and driver.get("vehicle_id"):
        await db.vehicles.update_one(
            {"_id": driver["vehicle_id"]},
            {"$set": {
                "is_verified": True,
                "verified_at": datetime.utcnow()
            }}
        )
    
    return {
        "message": f"Driver {'approved' if is_verified else 'rejected'} successfully",
        "driver_id": driver_id,
        "is_verified": is_verified
    }

@router.put("/drivers/{driver_id}/vehicles/{vehicle_id}/verify")
async def verify_driver_vehicle(
    driver_id: str,
    vehicle_id: str,
    is_verified: bool,
    current_user: dict = Depends(get_current_admin),
    db: "AsyncIOMotorDatabase" = Depends(get_database)  # type: ignore
):
    """Verify or reject driver vehicle"""
    result = await db.vehicles.update_one(
        {
            "_id": ObjectId(vehicle_id),
            "driver_id": ObjectId(driver_id)
        },
        {
            "$set": {
                "is_verified": is_verified,
                "verified_at": datetime.utcnow() if is_verified else None
            }
        }
    )
    
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Vehicle not found")
    
    return {"message": f"Vehicle {'verified' if is_verified else 'rejected'} successfully"}

@router.get("/rides")
async def get_all_rides(
    status: Optional[str] = None,
    from_date: Optional[datetime] = None,
    to_date: Optional[datetime] = None,
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
    current_user: dict = Depends(get_current_admin),
    db: "AsyncIOMotorDatabase" = Depends(get_database)  # type: ignore
):
    """Get all rides with filtering"""
    query: Dict[str, Any] = {}
    
    if status:
        query["status"] = status
    
    if from_date or to_date:
        query["created_at"] = {}
        if from_date:
            query["created_at"]["$gte"] = from_date
        if to_date:
            query["created_at"]["$lte"] = to_date
    
    total = await db.rides.count_documents(query)
    rides = await db.rides.find(query).sort("created_at", -1).skip(skip).limit(limit).to_list(length=limit)
    
    return {
        "total": total,
        "rides": [
            {
                "id": str(r["_id"]),
                "customer_id": str(r["customer_id"]),
                "driver_id": str(r["driver_id"]) if r.get("driver_id") else None,
                "status": r["status"],
                "ride_type": r["ride_type"],
                "distance_km": r.get("distance_km"),
                "fare": r.get("fare"),
                "created_at": r["created_at"],
                "completed_at": r.get("completed_at")
            }
            for r in rides
        ]
    }

@router.get("/analytics/revenue")
async def get_revenue_analytics(
    days: int = Query(7, ge=1, le=90),
    current_user: dict = Depends(get_current_admin),
    db: "AsyncIOMotorDatabase" = Depends(get_database)  # type: ignore
):
    """Get revenue analytics for the specified number of days"""
    start_date = datetime.utcnow() - timedelta(days=days)
    
    pipeline = [
        {
            "$match": {
                "status": "completed",
                "completed_at": {"$gte": start_date}
            }
        },
        {
            "$group": {
                "_id": {
                    "$dateToString": {
                        "format": "%Y-%m-%d",
                        "date": "$completed_at"
                    }
                },
                "total_rides": {"$sum": 1},
                "total_revenue": {"$sum": "$fare"},
                "avg_fare": {"$avg": "$fare"}
            }
        },
        {
            "$sort": {"_id": 1}
        }
    ]
    
    cursor = db.rides.aggregate(pipeline)
    results = await cursor.to_list(length=days)
    
    total_revenue = sum(r["total_revenue"] for r in results)
    total_rides = sum(r["total_rides"] for r in results)
    commission = total_revenue * settings.PLATFORM_COMMISSION
    
    return {
        "period_days": days,
        "total_revenue": round(total_revenue, 2),
        "platform_commission": round(commission, 2),
        "driver_earnings": round(total_revenue - commission, 2),
        "total_rides": total_rides,
        "avg_fare": round(total_revenue / total_rides, 2) if total_rides > 0 else 0,
        "daily_breakdown": [
            {
                "date": r["_id"],
                "rides": r["total_rides"],
                "revenue": round(r["total_revenue"], 2),
                "avg_fare": round(r["avg_fare"], 2)
            }
            for r in results
        ]
    }

@router.get("/pricing/rules")
async def get_pricing_rules(
    current_user: dict = Depends(get_current_admin)
):
    """Get current pricing rules"""
    return {
        "base_fare": settings.BASE_FARE,
        "per_km_rate": settings.PER_KM_RATE,
        "per_minute_rate": settings.PER_MINUTE_RATE,
        "platform_commission": settings.PLATFORM_COMMISSION * 100,  # As percentage
        "cancellation_fee": settings.CANCELLATION_FEE,
        "minimum_fare": settings.MINIMUM_FARE,
        "peak_hour_multiplier": settings.PEAK_HOUR_MULTIPLIER,
        "night_hour_multiplier": settings.NIGHT_HOUR_MULTIPLIER
    }

# Support Tickets endpoints
@router.get("/support/tickets")
async def get_support_tickets(
    status: Optional[str] = Query(None),
    priority: Optional[str] = Query(None),
    category: Optional[str] = Query(None),
    current_user: dict = Depends(get_current_admin),
    db: "AsyncIOMotorDatabase" = Depends(get_database)  # type: ignore
):
    """Get all support tickets with optional filtering"""
    try:
        match_conditions = {}
        
        if status and status != 'all':
            match_conditions["status"] = status
        if priority and priority != 'all':
            match_conditions["priority"] = priority
        if category and category != 'all':
            match_conditions["category"] = category
        
        # Get total counts for stats
        total_count = await db.support_tickets.count_documents({})
        open_count = await db.support_tickets.count_documents({"status": "open"})
        in_progress_count = await db.support_tickets.count_documents({"status": "in-progress"})
        resolved_count = await db.support_tickets.count_documents({"status": "resolved"})
        
        tickets_cursor = db.support_tickets.find(match_conditions).sort("created_at", -1)
        tickets = await tickets_cursor.to_list(length=100)
        
        serialized_tickets = []
        for t in tickets:
            try:
                serialized_tickets.append({
                    "id": str(t["_id"]),
                    "customer_id": str(t.get("customer_id", "")),
                    "customer_name": t.get("customer_name", "Unknown User"),
                    "customer_phone": t.get("customer_phone", "No Phone"),
                    "subject": t.get("subject", "No Subject"),
                    "description": t.get("description", ""),
                    "category": t.get("category", "other"),
                    "priority": t.get("priority", "medium"),
                    "status": t.get("status", "open"),
                    "action_taken": t.get("action_taken"),
                    "investigation_notes": t.get("investigation_notes"),
                    "resolved_by": str(t["resolved_by"]) if t.get("resolved_by") else None,
                    "resolved_at": t.get("resolved_at"),
                    "created_at": t.get("created_at"),
                    "updated_at": t.get("updated_at", t.get("created_at"))
                })
            except Exception as e:
                print(f"Error serializing ticket {t.get('_id')}: {e}")
                continue
                
        return {
            "tickets": serialized_tickets,
            "counts": {
                "total": total_count,
                "open": open_count,
                "in_progress": in_progress_count,
                "resolved": resolved_count
            }
        }
    except Exception as e:
        print(f"Error fetching support tickets: {e}")
        raise HTTPException(status_code=500, detail=str(e))

from app.schemas.support import SupportTicketResolve, SupportTicketUpdate

@router.post("/support/tickets/{ticket_id}/resolve")
async def resolve_ticket(
    ticket_id: str,
    resolve_data: SupportTicketResolve,
    current_user: dict = Depends(get_current_admin),
    db: "AsyncIOMotorDatabase" = Depends(get_database)  # type: ignore
):
    """Mark a support ticket as resolved with action taken and investigation notes"""
    ticket = await db.support_tickets.find_one({"_id": ObjectId(ticket_id)})
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")
    
    update_data = {
        "status": "resolved",
        "action_taken": resolve_data.action_taken,
        "investigation_notes": resolve_data.investigation_notes,
        "resolved_by": ObjectId(current_user["_id"]),
        "resolved_at": datetime.utcnow(),
        "updated_at": datetime.utcnow()
    }
    
    await db.support_tickets.update_one(
        {"_id": ObjectId(ticket_id)},
        {"$set": update_data}
    )
    
    return {"message": "Ticket resolved successfully"}

@router.put("/support/tickets/{ticket_id}")
async def update_ticket(
    ticket_id: str,
    ticket_data: SupportTicketUpdate,
    current_user: dict = Depends(get_current_admin),
    db: "AsyncIOMotorDatabase" = Depends(get_database)  # type: ignore
):
    """Update a support ticket"""
    ticket = await db.support_tickets.find_one({"_id": ObjectId(ticket_id)})
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")
    
    update_data = {"updated_at": datetime.utcnow()}
    
    if ticket_data.status:
        update_data["status"] = ticket_data.status
    if ticket_data.priority:
        update_data["priority"] = ticket_data.priority
    
    await db.support_tickets.update_one(
        {"_id": ObjectId(ticket_id)},
        {"$set": update_data}
    )
    
    return {"message": "Ticket updated successfully"}

# Safety endpoints (mock implementation)
# Safety endpoints
@router.get("/safety/incidents")
async def get_safety_incidents(
    severity: Optional[str] = Query(None),
    status: Optional[str] = Query(None),
    current_user: dict = Depends(get_current_admin),
    db: "AsyncIOMotorDatabase" = Depends(get_database)  # type: ignore
):
    """Get safety incidents from database"""
    match_conditions = {}
    
    if severity and severity != 'all':
        match_conditions["severity"] = severity
    
    if status and status != 'all':
        match_conditions["status"] = status
        
    # Get counts
    total_count = await db.safety_incidents.count_documents({})
    critical_count = await db.safety_incidents.count_documents({"severity": "critical"})
    investigating_count = await db.safety_incidents.count_documents({"status": "investigating"})
    resolved_count = await db.safety_incidents.count_documents({"status": "resolved"})
    
    cursor = db.safety_incidents.find(match_conditions).sort("timestamp", -1)
    incidents = await cursor.to_list(length=100)
    
    serialized_incidents = []
    for i in incidents:
        serialized_incidents.append({
            "id": str(i["_id"]),
            "user_id": str(i.get("user_id", "")),
            "user_name": i.get("user_name", "Unknown"),
            "user_phone": i.get("user_phone", ""),
            "type": i.get("type", "Unknown"),
            "severity": i.get("severity", "medium"),
            "description": i.get("description", ""),
            "location": i.get("location", ""),
            "ride_id": str(i.get("ride_id")) if i.get("ride_id") else None,
            "status": i.get("status", "reported"),
            "timestamp": i.get("timestamp"),
            "created": i.get("created_at"),
            "action_taken": i.get("admin_reply"),
            "admin_reply": i.get("admin_reply"),
            "notes": i.get("notes")
        })
        
    return {
        "incidents": serialized_incidents,
        "counts": {
            "total": total_count,
            "critical": critical_count,
            "investigating": investigating_count,
            "resolved": resolved_count
        }
    }

@router.put("/safety/incidents/{incident_id}/status")
async def update_incident_status(
    incident_id: str,
    status: str = Body(..., embed=True),
    reply: Optional[str] = Body(None, embed=True),
    current_user: dict = Depends(get_current_admin),
    db: "AsyncIOMotorDatabase" = Depends(get_database)  # type: ignore
):
    """Update safety incident status and optional reply"""
    incident = await db.safety_incidents.find_one({"_id": ObjectId(incident_id)})
    if not incident:
        raise HTTPException(status_code=404, detail="Incident not found")
        
    update_data = {
        "status": status,
        "updated_at": datetime.utcnow()
    }
    
    if reply:
        update_data["admin_reply"] = reply
        update_data["resolved_by"] = current_user["_id"]
        update_data["resolved_at"] = datetime.utcnow()
        
    await db.safety_incidents.update_one(
        {"_id": ObjectId(incident_id)},
        {"$set": update_data}
    )
    
    return {"message": f"Incident status updated to {status}"}

@router.delete("/safety/incidents/{incident_id}")
async def delete_incident(
    incident_id: str,
    current_user: dict = Depends(get_current_admin),
    db: "AsyncIOMotorDatabase" = Depends(get_database)  # type: ignore
):
    """Delete safety incident"""
    result = await db.safety_incidents.delete_one({"_id": ObjectId(incident_id)})
    
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Incident not found")
        
    return {"message": "Incident deleted"}
