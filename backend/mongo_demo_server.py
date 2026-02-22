"""
MongoDB Demo Server for Real-time Customer-Driver Updates
"""
from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from datetime import datetime, timedelta
from typing import List, Optional, Union
from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase
from bson import ObjectId
import random
import string

# MongoDB connection
client: Optional[AsyncIOMotorClient] = None
db: Optional[AsyncIOMotorDatabase] = None

async def connect_to_mongo():
    global client, db
    try:
        client = AsyncIOMotorClient("mongodb://localhost:27017")
        db = client.ride_aggregator
        print("✅ Connected to MongoDB: ride_aggregator")
    except Exception as e:
        print(f"❌ Failed to connect to MongoDB: {e}")
        raise

async def close_mongo_connection():
    global client
    if client:
        client.close()
        print("📤 MongoDB connection closed")

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    await connect_to_mongo()
    yield
    # Shutdown
    await close_mongo_connection()

app = FastAPI(title="MongoDB Demo Ride Aggregator API", lifespan=lifespan)

# Enable CORS - Comprehensive configuration for development
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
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
        "http://localhost:8000",    # Backend service
        "*"                         # Allow all origins for development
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

class Location(BaseModel):
    address: str
    latitude: float = 0.0
    longitude: float = 0.0
    coordinates: List[float] = []

class RideRequest(BaseModel):
    pickup_location: Location
    dropoff_location: Location
    ride_type: str = "car"  # bike, auto, car, premium
    passenger_count: int = 1
    fare: Optional[float] = None
    estimated_fare: Optional[float] = None
    distance_km: Optional[float] = None
    estimated_duration_min: Optional[float] = None

class RideResponse(BaseModel):
    id: str
    customer_id: str
    driver_id: Optional[str] = None
    pickup_location: Location
    dropoff_location: Location
    ride_type: str
    status: str
    fare: Optional[float] = None
    created_at: str
    otp: Optional[str] = None

class OTPValidation(BaseModel):
    otp: str

class OTPResponse(BaseModel):
    valid: bool
    message: str
    ride_status: Optional[str] = None
    ride_data: Optional[dict] = None

@app.get("/")
def root():
    return {"message": "MongoDB Demo API - Real-time Updates Enabled!"}

@app.get("/health")
def health_check():
    return {"status": "healthy", "database": "mongodb", "timestamp": datetime.now().isoformat()}

# CORS Preflight handlers - Fix CORS issues for frontend
@app.options("/api/v1/customer/rides/demo")
async def customer_rides_options():
    return {}

@app.options("/api/v1/driver/rides/available/demo")  
async def driver_available_rides_options():
    return {}

@app.options("/api/v1/driver/rides/{ride_id}/accept/demo")
async def driver_accept_ride_options(ride_id: str):
    return {}

@app.options("/api/v1/rides/{ride_id}/demo")
async def get_ride_status_options(ride_id: str):
    return {}

@app.options("/api/v1/driver/rides/{ride_id}/verify-otp")
async def verify_otp_options(ride_id: str):
    return {}

@app.options("/api/v1/rides/{ride_id}/start")
async def start_trip_options(ride_id: str):
    return {}

@app.options("/api/v1/rides/{ride_id}/complete")
async def complete_ride_options(ride_id: str):
    return {}

# Utility endpoints
@app.delete("/api/v1/admin/cleanup-old-rides")
async def cleanup_old_rides():
    """Clean up old test rides from the database"""
    if db is None:
        raise HTTPException(status_code=500, detail="Database connection not available")
    
    # Delete rides older than 1 hour
    one_hour_ago = datetime.now() - timedelta(hours=1)
    
    result = await db.rides.delete_many({
        "created_at": {"$lt": one_hour_ago}
    })
    
    print(f"🗑️ Cleaned up {result.deleted_count} old ride(s)")
    
    return {
        "message": f"Deleted {result.deleted_count} old ride(s)",
        "deleted_count": result.deleted_count
    }

@app.delete("/api/v1/admin/cleanup-all-rides")
async def cleanup_all_rides():
    """Clean up ALL rides from the database (use with caution!)"""
    if db is None:
        raise HTTPException(status_code=500, detail="Database connection not available")
    
    result = await db.rides.delete_many({})
    
    print(f"🗑️ Cleaned up ALL {result.deleted_count} ride(s)")
    
    return {
        "message": f"Deleted ALL {result.deleted_count} ride(s)",
        "deleted_count": result.deleted_count
    }

# Customer endpoints
@app.post("/api/v1/customer/rides/demo", response_model=RideResponse)
async def create_demo_ride(ride_request: RideRequest):
    """Create a demo ride request using MongoDB"""
    
    print(f"\n{'='*60}")
    print(f"📥 RECEIVED RIDE REQUEST:")
    print(f"  - Fare: ₹{ride_request.fare or ride_request.estimated_fare}")
    print(f"  - Distance: {ride_request.distance_km} km")
    print(f"  - Duration: {ride_request.estimated_duration_min} min")
    print(f"  - Ride Type: {ride_request.ride_type}")
    print(f"  - Pickup: {ride_request.pickup_location.address}")
    print(f"  - Dropoff: {ride_request.dropoff_location.address}")
    print(f"{'='*60}\n")
    
    ride_id = ObjectId()
    customer_id = ObjectId()
    
    # Ensure coordinates are set
    if not ride_request.pickup_location.coordinates:
        ride_request.pickup_location.coordinates = [
            ride_request.pickup_location.longitude,
            ride_request.pickup_location.latitude
        ]
    if not ride_request.dropoff_location.coordinates:
        ride_request.dropoff_location.coordinates = [
            ride_request.dropoff_location.longitude,
            ride_request.dropoff_location.latitude
        ]
    
    # Get the fare from either fare or estimated_fare field
    fare_value = ride_request.fare or ride_request.estimated_fare or 150.0
    
    ride_data = {
        "_id": ride_id,
        "customer_id": customer_id,
        "driver_id": None,
        "pickup_location": {
            "type": "Point",
            "coordinates": ride_request.pickup_location.coordinates,
            "address": ride_request.pickup_location.address,
            "latitude": ride_request.pickup_location.latitude,
            "longitude": ride_request.pickup_location.longitude
        },
        "dropoff_location": {
            "type": "Point", 
            "coordinates": ride_request.dropoff_location.coordinates,
            "address": ride_request.dropoff_location.address,
            "latitude": ride_request.dropoff_location.latitude,
            "longitude": ride_request.dropoff_location.longitude
        },
        "ride_type": ride_request.ride_type,
        "status": "searching_driver",
        "fare": fare_value,
        "distance_km": ride_request.distance_km or 0.0,
        "estimated_duration_min": ride_request.estimated_duration_min or 0.0,
        "created_at": datetime.now(),
        "passenger_count": ride_request.passenger_count
    }
    
    print(f"📝 Creating ride with fare: ₹{fare_value}, distance: {ride_request.distance_km} km, duration: {ride_request.estimated_duration_min} min")
    
    # Insert into MongoDB
    if db is None:
        raise HTTPException(status_code=500, detail="Database connection not available")
    await db.rides.insert_one(ride_data)
    
    print(f"✅ Created MongoDB ride: {str(ride_id)}, Status: searching_driver, Fare: ₹{fare_value}")
    print(f"✅ STORED IN DATABASE:")
    print(f"  - Fare: ₹{ride_data['fare']}")
    print(f"  - Distance: {ride_data['distance_km']} km")
    print(f"  - Duration: {ride_data['estimated_duration_min']} min\n")
    
    return RideResponse(
        id=str(ride_id),
        customer_id=str(customer_id),
        pickup_location=ride_request.pickup_location,
        dropoff_location=ride_request.dropoff_location,
        ride_type=ride_request.ride_type,
        status="searching_driver",
        fare=fare_value,
        created_at=datetime.now().isoformat()
    )

# Driver endpoints
@app.get("/api/v1/driver/rides/available/demo")
async def get_available_rides_demo():
    """Get available rides from MongoDB - only recent rides (last 10 minutes)"""
    
    if db is None:
        raise HTTPException(status_code=500, detail="Database connection not available")
    
    # Only show rides created in the last 10 minutes to avoid old test data
    ten_minutes_ago = datetime.now() - timedelta(minutes=10)
    
    cursor = db.rides.find({
        "status": "searching_driver",
        "created_at": {"$gte": ten_minutes_ago}  # Only recent rides
    })
    rides = await cursor.to_list(length=20)
    
    available_rides = []
    for ride in rides:
        # Handle datetime conversion safely
        created_at = ride["created_at"]
        if isinstance(created_at, datetime):
            created_at_str = created_at.isoformat()
        else:
            created_at_str = str(created_at) if created_at else ""
        
        ride_info = {
            "id": str(ride["_id"]),
            "customer_id": str(ride["customer_id"]),
            "customer_name": "Customer",  # Default name for demo
            "pickup_location": ride["pickup_location"],
            "dropoff_location": ride["dropoff_location"],
            "ride_type": ride["ride_type"],
            "status": ride["status"],
            "fare": ride.get("fare", 150),
            "estimated_fare": ride.get("fare", 150),
            "distance_km": ride.get("distance_km", 0),
            "estimated_duration": ride.get("estimated_duration_min", 0),
            "created_at": created_at_str,
            "expires_at": int(datetime.now().timestamp() * 1000) + 30000,  # 30 seconds from now
        }
        
        print(f"\n🚗 Returning ride to driver:")
        print(f"  - ID: {ride_info['id']}")
        print(f"  - Fare: ₹{ride_info['fare']}")
        print(f"  - Distance: {ride_info['distance_km']} km")
        print(f"  - Duration: {ride_info['estimated_duration']} min")
        
        available_rides.append(ride_info)
    
    if len(available_rides) == 0:
        print(f"\n📭 No recent ride requests found (only showing rides from last 10 minutes)")
    else:
        print(f"\n✅ Found {len(available_rides)} recent available ride(s) in MongoDB")
    
    return {
        "ride_requests": [],
        "nearby_rides": available_rides
    }

@app.post("/api/v1/driver/rides/{ride_id}/accept/demo")
async def accept_ride_demo(ride_id: str):
    """Accept a ride request using MongoDB"""
    
    if db is None:
        raise HTTPException(status_code=500, detail="Database connection not available")
    
    try:
        obj_id = ObjectId(ride_id)
    except:
        raise HTTPException(status_code=400, detail="Invalid ride ID")
    
    ride = await db.rides.find_one({"_id": obj_id})
    if not ride:
        raise HTTPException(status_code=404, detail="Ride not found")
    
    if ride["status"] != "searching_driver":
        raise HTTPException(status_code=400, detail="Ride is not available for acceptance")
    
    demo_driver_id = ObjectId()
    
    # Generate 4-digit OTP for customer
    otp = ''.join(random.choices(string.digits, k=4))
    
    # Update ride status in MongoDB with OTP
    update_result = await db.rides.update_one(
        {"_id": obj_id},
        {
            "$set": {
                "driver_id": demo_driver_id,
                "status": "driver_assigned",
                "accepted_at": datetime.now(),
                "otp": otp,
                "otp_verified": False
            }
        }
    )
    
    if update_result.modified_count == 0:
        raise HTTPException(status_code=500, detail="Failed to update ride")
    
    print(f"✅ MongoDB: Ride {ride_id} accepted by driver {str(demo_driver_id)}")
    
    updated_ride = await db.rides.find_one({"_id": obj_id})
    
    return {
        "message": "Ride accepted successfully",
        "ride": {
            "id": str(updated_ride["_id"]),
            "customer_id": str(updated_ride["customer_id"]),
            "driver_id": str(updated_ride["driver_id"]),
            "pickup_location": updated_ride["pickup_location"],
            "dropoff_location": updated_ride["dropoff_location"],
            "fare": updated_ride.get("fare", 150),  # Use 'fare' field which actually exists
            "estimated_fare": updated_ride.get("fare", 150),  # Also provide as estimated_fare for compatibility
            "distance_km": updated_ride.get("distance_km", 0),
            "estimated_duration": updated_ride.get("estimated_duration_min", 0),
            "estimated_duration_min": updated_ride.get("estimated_duration_min", 0),
            "ride_type": updated_ride["ride_type"],
            "status": updated_ride["status"],
            "accepted_at": updated_ride["accepted_at"].isoformat(),
            "otp": updated_ride["otp"],  # Customer will receive this OTP
            "customer_name": "Customer"  # Default name for demo
        }
    }

@app.post("/api/v1/driver/rides/{ride_id}/verify-otp")
async def verify_ride_otp(ride_id: str, otp_data: OTPValidation):
    """Driver validates OTP provided by customer"""
    
    if db is None:
        raise HTTPException(status_code=500, detail="Database connection not available")
    
    try:
        obj_id = ObjectId(ride_id)
    except:
        raise HTTPException(status_code=400, detail="Invalid ride ID")
    
    # Find the ride
    ride = await db.rides.find_one({"_id": obj_id})
    if not ride:
        raise HTTPException(status_code=404, detail="Ride not found")
    
    # Check if ride has a driver assigned
    if ride["status"] != "driver_assigned":
        raise HTTPException(status_code=400, detail="Ride is not ready for OTP verification")
    
    # Check if OTP is already verified
    if ride.get("otp_verified", False):
        return OTPResponse(
            valid=True,
            message="OTP already verified",
            ride_status="otp_verified"
        )
    
    # Validate OTP
    if ride.get("otp") == otp_data.otp:
        # Update ride to mark OTP as verified and change status
        await db.rides.update_one(
            {"_id": obj_id},
            {
                "$set": {
                    "otp_verified": True,
                    "status": "otp_verified",
                    "otp_verified_at": datetime.now()
                }
            }
        )
        
        print(f"✅ MongoDB: OTP verified for ride {ride_id}")
        
        # Get the updated ride with all details
        updated_ride = await db.rides.find_one({"_id": obj_id})
        
        return OTPResponse(
            valid=True,
            message="OTP verified successfully! You can now start the trip.",
            ride_status="otp_verified",
            ride_data={
                "id": str(updated_ride["_id"]),
                "fare": updated_ride.get("fare", 150),
                "estimated_fare": updated_ride.get("fare", 150),
                "distance_km": updated_ride.get("distance_km", 0),
                "estimated_duration": updated_ride.get("estimated_duration_min", 0),
                "estimated_duration_min": updated_ride.get("estimated_duration_min", 0),
                "customer_name": updated_ride.get("customer_name", "Customer"),
                "pickup_location": updated_ride.get("pickup_location", {}),
                "dropoff_location": updated_ride.get("dropoff_location", {})
            }
        )
    else:
        print(f"❌ MongoDB: Invalid OTP attempt for ride {ride_id}")
        
        return OTPResponse(
            valid=False,
            message="Invalid OTP. Please ask the customer for the correct OTP.",
            ride_status=ride["status"]
        )

@app.put("/api/v1/rides/{ride_id}/start")
async def start_trip(ride_id: str):
    """Start a trip after OTP verification (driver action)"""
    if db is None:
        raise HTTPException(status_code=500, detail="Database connection not available")
    
    try:
        obj_id = ObjectId(ride_id)
    except:
        raise HTTPException(status_code=400, detail="Invalid ride ID")
    
    ride = await db.rides.find_one({"_id": obj_id})
    if not ride:
        raise HTTPException(status_code=404, detail="Ride not found")
    
    # Only allow starting for driver_assigned or otp_verified rides
    if ride["status"] not in ["driver_assigned", "otp_verified"]:
        raise HTTPException(status_code=400, detail=f"Cannot start trip with status: {ride['status']}")
    
    # Update ride status to in_progress
    update_result = await db.rides.update_one(
        {"_id": obj_id},
        {
            "$set": {
                "status": "in_progress",
                "trip_started_at": datetime.now()
            }
        }
    )
    
    if update_result.modified_count == 0:
        raise HTTPException(status_code=500, detail="Failed to start trip")
    
    print(f"✅ MongoDB: Trip started for ride {ride_id}")
    
    updated_ride = await db.rides.find_one({"_id": obj_id})
    
    return {
        "message": "Trip started successfully",
        "ride": {
            "id": str(updated_ride["_id"]),
            "status": updated_ride["status"],
            "fare": updated_ride.get("fare", 150),
            "estimated_fare": updated_ride.get("fare", 150),
            "distance_km": updated_ride.get("distance_km", 0),
            "estimated_duration": updated_ride.get("estimated_duration_min", 0),
            "estimated_duration_min": updated_ride.get("estimated_duration_min", 0),
            "customer_name": updated_ride.get("customer_name", "Customer"),
            "pickup_location": updated_ride.get("pickup_location", {}),
            "dropoff_location": updated_ride.get("dropoff_location", {}),
            "trip_started_at": updated_ride["trip_started_at"].isoformat()
        }
    }

@app.get("/api/v1/rides/{ride_id}/demo") 
async def get_ride_status_demo(ride_id: str):
    """Get ride status from MongoDB for customer updates"""
    
    if db is None:
        raise HTTPException(status_code=500, detail="Database connection not available")
    
    try:
        obj_id = ObjectId(ride_id)
    except:
        raise HTTPException(status_code=400, detail="Invalid ride ID")
    
    ride = await db.rides.find_one({"_id": obj_id})
    if not ride:
        raise HTTPException(status_code=404, detail="Ride not found")
    
    # Handle datetime fields safely
    created_at = ride["created_at"]
    if isinstance(created_at, datetime):
        created_at_str = created_at.isoformat()
    else:
        created_at_str = str(created_at) if created_at else ""
        
    accepted_at = ride.get("accepted_at")
    if accepted_at and isinstance(accepted_at, datetime):
        accepted_at_str = accepted_at.isoformat()
    elif accepted_at:
        accepted_at_str = str(accepted_at)
    else:
        accepted_at_str = None
    
    return {
        "id": str(ride["_id"]),
        "customer_id": str(ride["customer_id"]),
        "driver_id": str(ride["driver_id"]) if ride.get("driver_id") else None,
        "pickup_location": ride["pickup_location"],
        "dropoff_location": ride["dropoff_location"],
        "ride_type": ride["ride_type"],
        "status": ride["status"],
        "fare": ride.get("fare"),
        "created_at": created_at_str,
        "accepted_at": accepted_at_str,
        "otp": ride.get("otp"),  # Include OTP for customer
        "otp_verified": ride.get("otp_verified", False)
    }

@app.get("/api/v1/rides")
async def list_all_rides():
    """List all rides from MongoDB for debugging"""
    if db is None:
        raise HTTPException(status_code=500, detail="Database connection not available")
    
    cursor = db.rides.find({})
    rides = await cursor.to_list(length=100)
    
    return {
        "total_rides": len(rides),
        "rides": [
            {
                "id": str(ride["_id"]),
                "status": ride["status"],
                "pickup": ride["pickup_location"]["address"],
                "dropoff": ride["dropoff_location"]["address"],
                "created_at": ride["created_at"].isoformat() if isinstance(ride["created_at"], datetime) else str(ride["created_at"]) if ride["created_at"] else ""
            }
            for ride in rides
        ]
    }

@app.put("/api/v1/rides/{ride_id}/cancel")
async def cancel_ride(ride_id: str):
    """Cancel a ride"""
    if db is None:
        raise HTTPException(status_code=500, detail="Database connection not available")
    
    try:
        obj_id = ObjectId(ride_id)
    except:
        raise HTTPException(status_code=400, detail="Invalid ride ID")
    
    ride = await db.rides.find_one({"_id": obj_id})
    if not ride:
        raise HTTPException(status_code=404, detail="Ride not found")
    
    # Only allow cancellation for certain statuses
    if ride["status"] in ["completed", "cancelled"]:
        raise HTTPException(status_code=400, detail=f"Cannot cancel ride with status: {ride['status']}")
    
    # Update ride status
    update_result = await db.rides.update_one(
        {"_id": obj_id},
        {
            "$set": {
                "status": "cancelled",
                "cancelled_at": datetime.now()
            }
        }
    )
    
    if update_result.modified_count == 0:
        raise HTTPException(status_code=500, detail="Failed to cancel ride")
    
    print(f"✅ MongoDB: Ride {ride_id} cancelled")
    
    updated_ride = await db.rides.find_one({"_id": obj_id})
    
    return {
        "message": "Ride cancelled successfully",
        "ride": {
            "id": str(updated_ride["_id"]),
            "status": updated_ride["status"],
            "cancelled_at": updated_ride["cancelled_at"].isoformat()
        }
    }

@app.put("/api/v1/rides/{ride_id}/complete")
async def complete_ride(ride_id: str):
    """Complete a ride (driver action)"""
    if db is None:
        raise HTTPException(status_code=500, detail="Database connection not available")
    
    try:
        obj_id = ObjectId(ride_id)
    except:
        raise HTTPException(status_code=400, detail="Invalid ride ID")
    
    ride = await db.rides.find_one({"_id": obj_id})
    if not ride:
        raise HTTPException(status_code=404, detail="Ride not found")
    
    # Only allow completion for in_progress or driver_assigned rides
    if ride["status"] not in ["driver_assigned", "in_progress"]:
        raise HTTPException(status_code=400, detail=f"Cannot complete ride with status: {ride['status']}")
    
    # Update ride status
    update_result = await db.rides.update_one(
        {"_id": obj_id},
        {
            "$set": {
                "status": "completed",
                "completed_at": datetime.now()
            }
        }
    )
    
    if update_result.modified_count == 0:
        raise HTTPException(status_code=500, detail="Failed to complete ride")
    
    print(f"✅ MongoDB: Ride {ride_id} completed")
    
    updated_ride = await db.rides.find_one({"_id": obj_id})
    
    return {
        "message": "Ride completed successfully",
        "ride": {
            "id": str(updated_ride["_id"]),
            "status": updated_ride["status"],
            "fare": updated_ride.get("fare", 150),
            "estimated_fare": updated_ride.get("fare", 150),
            "distance_km": updated_ride.get("distance_km", 0),
            "estimated_duration": updated_ride.get("estimated_duration_min", 0),
            "customer_name": updated_ride.get("customer_name", "Customer"),
            "completed_at": updated_ride["completed_at"].isoformat()
        }
    }

@app.get("/api/v1/customer/rides/history")
async def get_ride_history(customer_id: str = None, status: str = None):
    """Get ride history for a customer"""
    if db is None:
        raise HTTPException(status_code=500, detail="Database connection not available")
    
    # Build query
    query: dict = {}
    if customer_id:
        try:
            query["customer_id"] = ObjectId(customer_id)
        except:
            raise HTTPException(status_code=400, detail="Invalid customer ID")
    
    if status:
        query["status"] = status
    
    # Get rides sorted by created_at descending
    cursor = db.rides.find(query).sort("created_at", -1)
    rides = await cursor.to_list(length=100)
    
    # Format rides for response
    formatted_rides = []
    for ride in rides:
        created_at = ride["created_at"]
        if isinstance(created_at, datetime):
            created_at_str = created_at.isoformat()
        else:
            created_at_str = str(created_at) if created_at else ""
        
        completed_at = ride.get("completed_at")
        cancelled_at = ride.get("cancelled_at")
        
        formatted_ride = {
            "id": str(ride["_id"]),
            "customer_id": str(ride["customer_id"]),
            "driver_id": str(ride["driver_id"]) if ride.get("driver_id") else None,
            "pickup_location": ride["pickup_location"],
            "dropoff_location": ride["dropoff_location"],
            "ride_type": ride["ride_type"],
            "status": ride["status"],
            "fare": ride.get("fare"),
            "estimated_fare": ride.get("fare"),  # Use 'fare' field for compatibility
            "distance_km": ride.get("distance_km"),
            "estimated_duration_min": ride.get("estimated_duration_min"),
            "created_at": created_at_str,
        }
        
        if completed_at:
            if isinstance(completed_at, datetime):
                formatted_ride["completed_at"] = completed_at.isoformat()
            else:
                formatted_ride["completed_at"] = str(completed_at)
        
        if cancelled_at:
            if isinstance(cancelled_at, datetime):
                formatted_ride["cancelled_at"] = cancelled_at.isoformat()
            else:
                formatted_ride["cancelled_at"] = str(cancelled_at)
        
        formatted_rides.append(formatted_ride)
    
    return {
        "total_rides": len(formatted_rides),
        "rides": formatted_rides
    }

@app.get("/api/v1/driver/rides/history")
async def get_driver_ride_history(driver_id: str = None, status: str = None):
    """Get ride history for a driver"""
    if db is None:
        raise HTTPException(status_code=500, detail="Database connection not available")
    
    # Build query
    query: dict = {}
    if driver_id:
        try:
            query["driver_id"] = ObjectId(driver_id)
        except:
            raise HTTPException(status_code=400, detail="Invalid driver ID")
    
    if status:
        query["status"] = status
    
    # Get rides sorted by created_at descending
    cursor = db.rides.find(query).sort("created_at", -1)
    rides = await cursor.to_list(length=100)
    
    # Format rides for response
    formatted_rides = []
    for ride in rides:
        created_at = ride["created_at"]
        if isinstance(created_at, datetime):
            created_at_str = created_at.isoformat()
        else:
            created_at_str = str(created_at) if created_at else ""
        
        completed_at = ride.get("completed_at")
        cancelled_at = ride.get("cancelled_at")
        accepted_at = ride.get("accepted_at")
        
        formatted_ride = {
            "id": str(ride["_id"]),
            "customer_id": str(ride["customer_id"]),
            "driver_id": str(ride["driver_id"]) if ride.get("driver_id") else None,
            "pickup_location": ride["pickup_location"],
            "dropoff_location": ride["dropoff_location"],
            "ride_type": ride["ride_type"],
            "status": ride["status"],
            "fare": ride.get("fare"),
            "estimated_fare": ride.get("fare"),  # Use 'fare' field for compatibility
            "distance_km": ride.get("distance_km"),
            "estimated_duration_min": ride.get("estimated_duration_min"),
            "created_at": created_at_str,
        }
        
        if accepted_at:
            if isinstance(accepted_at, datetime):
                formatted_ride["accepted_at"] = accepted_at.isoformat()
            else:
                formatted_ride["accepted_at"] = str(accepted_at)
        
        if completed_at:
            if isinstance(completed_at, datetime):
                formatted_ride["completed_at"] = completed_at.isoformat()
            else:
                formatted_ride["completed_at"] = str(completed_at)
        
        if cancelled_at:
            if isinstance(cancelled_at, datetime):
                formatted_ride["cancelled_at"] = cancelled_at.isoformat()
            else:
                formatted_ride["cancelled_at"] = str(cancelled_at)
        
        formatted_rides.append(formatted_ride)
    
    return {
        "total_rides": len(formatted_rides),
        "rides": formatted_rides
    }

if __name__ == "__main__":
    import uvicorn
    print("🚀 Starting MongoDB Demo Server...")
    print("Services:")
    print("  POST   /api/v1/customer/rides/demo - Create ride (MongoDB)")
    print("  GET    /api/v1/driver/rides/available/demo - Get available rides (last 10 min)")
    print("  POST   /api/v1/driver/rides/{id}/accept/demo - Accept ride")
    print("  POST   /api/v1/driver/rides/{id}/verify-otp - Verify customer OTP")
    print("  GET    /api/v1/rides/{id}/demo - Get ride status (real-time)")
    print("  PUT    /api/v1/rides/{id}/start - Start trip")
    print("  PUT    /api/v1/rides/{id}/cancel - Cancel ride")
    print("  PUT    /api/v1/rides/{id}/complete - Complete ride")
    print("  GET    /api/v1/customer/rides/history - Get customer ride history")
    print("  GET    /api/v1/driver/rides/history - Get driver ride history")
    print("  GET    /api/v1/rides - Debug: List all rides")
    print("\n🗑️  Cleanup Utilities:")
    print("  DELETE /api/v1/admin/cleanup-old-rides - Remove rides older than 1 hour")
    print("  DELETE /api/v1/admin/cleanup-all-rides - Remove ALL rides (caution!)")
    print("\n✅ Real-time customer-driver updates enabled!")
    print("📝 Only showing rides from the last 10 minutes to drivers")
    print()
    uvicorn.run(app, host="0.0.0.0", port=9000)