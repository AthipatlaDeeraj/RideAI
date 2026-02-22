from fastapi import APIRouter, Depends, HTTPException, status, Query
from motor.motor_asyncio import AsyncIOMotorDatabase
from typing import List
from bson import ObjectId
from app.database import get_database
from app.middleware.auth import get_current_driver
from app.schemas.ride import RideResponse, RideRating, DriverLocationUpdate
from app.schemas.vehicle import VehicleCreate, VehicleResponse, DocumentUpload
from app.services.ride_service import RideService
from datetime import datetime

router = APIRouter(prefix="/driver", tags=["Driver"])

def serialize_ride(ride: dict) -> dict:
    """Serialize ride document for driver"""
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
        "otp": ride.get("otp"),
        "passenger_count": ride.get("passenger_count", 1),
        "notes": ride.get("notes"),
        "created_at": ride["created_at"],
        "started_at": ride.get("started_at"),
        "completed_at": ride.get("completed_at")
    }

@router.get("/rides/available", response_model=List[RideResponse])
async def get_available_rides(
    latitude: float = Query(..., ge=-90, le=90),
    longitude: float = Query(..., ge=-180, le=180),
    radius_km: float = Query(5, ge=1, le=50),
    current_user: dict = Depends(get_current_driver),
    db: "AsyncIOMotorDatabase" = Depends(get_database)  # type: ignore
):
    """Get available rides near driver's location"""
    # Check if driver is online and verified
    if not current_user.get("is_verified", False):
        raise HTTPException(status_code=403, detail="Driver not verified")
        
    if current_user.get("status") != "online":
        raise HTTPException(status_code=400, detail="Driver must be online to see available rides")
    
    # Update driver's current location
    ride_service = RideService(db)
    await ride_service.update_driver_location(str(current_user["_id"]), latitude, longitude)
    
    # Get ride notifications for this driver
    notifications = await ride_service.get_driver_notifications(str(current_user["_id"]))
    
    # Also get general available rides in area
    rides = await db.rides.find({
        "status": "searching_driver",
        "pickup_location.coordinates": {
            "$near": {
                "$geometry": {
                    "type": "Point",
                    "coordinates": [longitude, latitude]
                },
                "$maxDistance": radius_km * 1000
            }
        }
    }).limit(20).to_list(length=20)
    
    return {
        "ride_requests": notifications,
        "nearby_rides": [serialize_ride(ride) for ride in rides]
    }

@router.get("/rides/available/demo")
async def get_available_rides_demo(
    db: "AsyncIOMotorDatabase" = Depends(get_database)  # type: ignore
):
    """Get available rides without authentication for testing"""
    
    # Get general available rides without location filtering for demo
    rides = await db.rides.find({
        "status": "searching_driver"
    }).limit(20).to_list(length=20)
    
    return {
        "ride_requests": [],
        "nearby_rides": [serialize_ride(ride) for ride in rides]
    }

@router.post("/rides/{ride_id}/accept")
async def accept_ride(
    ride_id: str,
    current_user: dict = Depends(get_current_driver),
    db: "AsyncIOMotorDatabase" = Depends(get_database)  # type: ignore
):
    """Accept a ride request (requires driver verification)"""
    ride_service = RideService(db)
    
    # Check if driver is verified
    if not current_user.get("is_verified", False):
        raise HTTPException(
            status_code=403,
            detail="Your account is pending admin verification. You cannot accept rides yet."
        )
    
    # Check if driver has active ride
    active_ride = await db.rides.find_one({
        "driver_id": current_user["_id"],
        "status": {"$in": ["driver_assigned", "in_progress"]}
    })
    
    if active_ride:
        raise HTTPException(
            status_code=400,
            detail="You already have an active ride"
        )
    
    try:
        ride = await ride_service.accept_ride(ride_id, str(current_user["_id"]))
        return {"message": "Ride accepted successfully", "ride": serialize_ride(ride)}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.post("/rides/{ride_id}/accept/demo")
async def accept_ride_demo(
    ride_id: str,
    db: "AsyncIOMotorDatabase" = Depends(get_database)  # type: ignore
):
    """Accept a ride request demo version without authentication"""
    from bson import ObjectId
    
    # Create a demo driver ID
    demo_driver_id = str(ObjectId())
    
    ride_service = RideService(db)
    
    try:
        ride = await ride_service.accept_ride(ride_id, demo_driver_id)
        return {"message": "Ride accepted successfully", "ride": serialize_ride(ride)}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.post("/rides/{ride_id}/start")
async def start_ride(
    ride_id: str,
    otp: str = Query(..., min_length=4, max_length=4),
    current_user: dict = Depends(get_current_driver),
    db: "AsyncIOMotorDatabase" = Depends(get_database)  # type: ignore
):
    """Start a ride with OTP verification"""
    ride_service = RideService(db)
    
    # Verify driver owns this ride
    ride = await db.rides.find_one({"_id": ObjectId(ride_id)})
    if not ride or str(ride.get("driver_id")) != str(current_user["_id"]):
        raise HTTPException(status_code=403, detail="Access denied")
    
    try:
        ride = await ride_service.start_ride(ride_id, otp)
        return {"message": "Ride started successfully", "ride": serialize_ride(ride)}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.post("/rides/{ride_id}/complete")
async def complete_ride(
    ride_id: str,
    current_user: dict = Depends(get_current_driver),
    db: "AsyncIOMotorDatabase" = Depends(get_database)  # type: ignore
):
    """Complete a ride"""
    ride_service = RideService(db)
    
    # Verify driver owns this ride
    ride = await db.rides.find_one({"_id": ObjectId(ride_id)})
    if not ride or str(ride.get("driver_id")) != str(current_user["_id"]):
        raise HTTPException(status_code=403, detail="Access denied")
    
    try:
        ride = await ride_service.complete_ride(ride_id)
        return {"message": "Ride completed successfully", "ride": serialize_ride(ride)}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.post("/rides/{ride_id}/cancel")
async def cancel_ride(
    ride_id: str,
    reason: str,
    current_user: dict = Depends(get_current_driver),
    db: "AsyncIOMotorDatabase" = Depends(get_database)  # type: ignore
):
    """Cancel a ride"""
    ride_service = RideService(db)
    
    # Verify driver owns this ride
    ride = await db.rides.find_one({"_id": ObjectId(ride_id)})
    if not ride or str(ride.get("driver_id")) != str(current_user["_id"]):
        raise HTTPException(status_code=403, detail="Access denied")
    
    try:
        ride = await ride_service.cancel_ride(ride_id, "driver", reason)
        return {"message": "Ride cancelled successfully", "ride": serialize_ride(ride)}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.get("/rides", response_model=List[RideResponse])
async def get_my_rides(
    limit: int = Query(30, ge=1, le=100),
    current_user: dict = Depends(get_current_driver),
    db: "AsyncIOMotorDatabase" = Depends(get_database)  # type: ignore
):
    """Get driver's ride history"""
    ride_service = RideService(db)
    rides = await ride_service.get_user_rides(str(current_user["_id"]), "driver", limit)
    return [serialize_ride(ride) for ride in rides]

@router.get("/earnings")
async def get_earnings(
    current_user: dict = Depends(get_current_driver),
    db: "AsyncIOMotorDatabase" = Depends(get_database)  # type: ignore
):
    """Get driver earnings summary"""
    # Aggregate completed rides earnings
    pipeline = [
        {
            "$match": {
                "driver_id": current_user["_id"],
                "status": "completed"
            }
        },
        {
            "$group": {
                "_id": None,
                "total_rides": {"$sum": 1},
                "total_earnings": {"$sum": "$fare"},
                "avg_fare": {"$avg": "$fare"}
            }
        }
    ]
    
    cursor = db.rides.aggregate(pipeline)
    result = await cursor.to_list(length=1)
    
    if not result:
        return {
            "total_rides": 0,
            "total_earnings": 0,
            "platform_commission": 0,
            "net_earnings": 0,
            "avg_fare": 0
        }
    
    from app.config import settings
    total_earnings = result[0]["total_earnings"]
    commission = total_earnings * settings.PLATFORM_COMMISSION
    
    return {
        "total_rides": result[0]["total_rides"],
        "total_earnings": round(total_earnings, 2),
        "platform_commission": round(commission, 2),
        "net_earnings": round(total_earnings - commission, 2),
        "avg_fare": round(result[0]["avg_fare"], 2)
    }

@router.post("/vehicles", status_code=status.HTTP_201_CREATED)
async def add_vehicle(
    vehicle: VehicleCreate,
    current_user: dict = Depends(get_current_driver),
    db: "AsyncIOMotorDatabase" = Depends(get_database)  # type: ignore
):
    """Add a new vehicle"""
    vehicle_doc = {
        **vehicle.model_dump(),
        "driver_id": current_user["_id"],
        "is_verified": False,
        "documents": {},
        "created_at": datetime.utcnow()
    }
    
    result = await db.vehicles.insert_one(vehicle_doc)
    vehicle_doc["_id"] = result.inserted_id
    
    return {
        "message": "Vehicle added successfully",
        "vehicle_id": str(result.inserted_id)
    }

@router.get("/vehicles")
async def get_vehicles(
    current_user: dict = Depends(get_current_driver),
    db: "AsyncIOMotorDatabase" = Depends(get_database)  # type: ignore
):
    """Get driver's vehicles"""
    vehicles = await db.vehicles.find({"driver_id": current_user["_id"]}).to_list(length=10)
    
    return [{
        "id": str(v["_id"]),
        "vehicle_type": v["vehicle_type"],
        "make": v["make"],
        "model": v["model"],
        "year": v["year"],
        "color": v["color"],
        "registration_number": v["registration_number"],
        "is_verified": v.get("is_verified", False),
        "documents": v.get("documents", {})
    } for v in vehicles]

@router.post("/vehicles/{vehicle_id}/documents")
async def upload_document(
    vehicle_id: str,
    document: DocumentUpload,
    current_user: dict = Depends(get_current_driver),
    db: "AsyncIOMotorDatabase" = Depends(get_database)  # type: ignore
):
    """Upload vehicle document"""
    vehicle = await db.vehicles.find_one({
        "_id": ObjectId(vehicle_id),
        "driver_id": current_user["_id"]
    })
    
    if not vehicle:
        raise HTTPException(status_code=404, detail="Vehicle not found")
    
    # Update document
    document_data = {
        "number": document.document_number,
        "status": "pending",
        "expiry_date": document.expiry_date,
        "uploaded_at": datetime.utcnow()
    }
    
    await db.vehicles.update_one(
        {"_id": ObjectId(vehicle_id)},
        {"$set": {f"documents.{document.document_type}": document_data}}
    )
    
    return {"message": "Document uploaded successfully"}

@router.post("/status")
async def update_online_status(
    is_online: bool,
    current_user: dict = Depends(get_current_driver),
    db: "AsyncIOMotorDatabase" = Depends(get_database)  # type: ignore
):
    """Set driver online/offline status"""
    ride_service = RideService(db)
    await ride_service.set_driver_online(str(current_user["_id"]), is_online)
    
    status = "online" if is_online else "offline"
    return {"message": f"Status updated to {status}", "status": status}

@router.post("/location")
async def update_location(
    location_update: DriverLocationUpdate,
    current_user: dict = Depends(get_current_driver),
    db: "AsyncIOMotorDatabase" = Depends(get_database)  # type: ignore
):
    """Update driver's current location"""
    ride_service = RideService(db)
    await ride_service.update_driver_location(
        str(current_user["_id"]),
        location_update.latitude,
        location_update.longitude
    )
    return {"message": "Location updated successfully"}

@router.get("/notifications")
async def get_ride_notifications(
    current_user: dict = Depends(get_current_driver),
    db: "AsyncIOMotorDatabase" = Depends(get_database)  # type: ignore
):
    """Get pending ride request notifications"""
    ride_service = RideService(db)
    notifications = await ride_service.get_driver_notifications(str(current_user["_id"]))
    return {"notifications": notifications}

@router.get("/active-ride")
async def get_active_ride(
    current_user: dict = Depends(get_current_driver),
    db: "AsyncIOMotorDatabase" = Depends(get_database)  # type: ignore
):
    """Get driver's current active ride"""
    active_ride = await db.rides.find_one({
        "driver_id": current_user["_id"],
        "status": {"$in": ["driver_assigned", "in_progress"]}
    })
    
    if not active_ride:
        return {"active_ride": None}
    
    ride_service = RideService(db)
    ride_details = await ride_service.get_ride_by_id(str(active_ride["_id"]))
    return {"active_ride": serialize_ride(ride_details) if ride_details else None}

@router.get("/profile")
async def get_profile(current_user: dict = Depends(get_current_driver)):
    """Get driver profile"""
    return {
        "id": str(current_user["_id"]),
        "email": current_user["email"],
        "phone": current_user["phone"],
        "name": current_user["name"],
        "profile_picture": current_user.get("profile_picture"),
        "rating": current_user.get("rating"),
        "total_rides": current_user.get("total_rides", 0),
        "created_at": current_user["created_at"]
    }
