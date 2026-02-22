"""
Simple demo server for testing customer-to-driver ride flow without MongoDB
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from datetime import datetime
import uuid
from typing import List, Optional

app = FastAPI(title="Demo Ride Aggregator API")

# Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:5177", "http://localhost:5178"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# In-memory storage
rides_db = {}
drivers_db = {}

class Location(BaseModel):
    address: str
    latitude: float = 0.0
    longitude: float = 0.0
    coordinates: List[float] = []

class RideRequest(BaseModel):
    pickup_location: Location
    dropoff_location: Location
    ride_type: str = "economy"
    passenger_count: int = 1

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

@app.get("/")
def root():
    return {"message": "Demo Ride Aggregator API is running!"}

@app.get("/health")
def health_check():
    return {"status": "healthy", "timestamp": datetime.now().isoformat()}

# Customer endpoints
@app.post("/api/v1/customer/rides/demo", response_model=RideResponse)
def create_demo_ride(ride_request: RideRequest):
    """Create a demo ride request without authentication for testing"""
    
    ride_id = str(uuid.uuid4())
    customer_id = str(uuid.uuid4())
    
    ride_data = {
        "id": ride_id,
        "customer_id": customer_id,
        "driver_id": None,
        "pickup_location": ride_request.pickup_location.dict(),
        "dropoff_location": ride_request.dropoff_location.dict(),
        "ride_type": ride_request.ride_type,
        "status": "searching_driver",
        "fare": 150.0,  # Demo fare
        "created_at": datetime.now().isoformat(),
        "passenger_count": ride_request.passenger_count
    }
    
    rides_db[ride_id] = ride_data
    print(f"Created ride: {ride_id}, Status: {ride_data['status']}")
    print(f"Total rides in DB: {len(rides_db)}")
    
    return RideResponse(**ride_data)

# Driver endpoints
@app.get("/api/v1/driver/rides/available/demo")
def get_available_rides_demo():
    """Get available rides without authentication for testing"""
    
    # Get general available rides without location filtering for demo
    available_rides = [
        ride for ride in rides_db.values() 
        if ride["status"] == "searching_driver"
    ]
    
    print(f"Available rides found: {len(available_rides)}")
    for ride in available_rides:
        print(f"  - Ride {ride['id'][:8]}... from {ride['pickup_location']['address']} to {ride['dropoff_location']['address']}")
    
    return {
        "ride_requests": [],
        "nearby_rides": available_rides
    }

@app.post("/api/v1/driver/rides/{ride_id}/accept/demo")
def accept_ride_demo(ride_id: str):
    """Accept a ride request demo version without authentication"""
    
    if ride_id not in rides_db:
        return {"error": "Ride not found"}, 404
    
    ride = rides_db[ride_id]
    
    if ride["status"] != "searching_driver":
        return {"error": "Ride is not available for acceptance"}, 400
    
    # Create demo driver ID
    demo_driver_id = str(uuid.uuid4())
    
    # Update ride status
    ride["driver_id"] = demo_driver_id
    ride["status"] = "driver_assigned"
    ride["accepted_at"] = datetime.now().isoformat()
    
    print(f"Ride {ride_id} accepted by driver {demo_driver_id}")
    print(f"Updated ride status to: {ride['status']}")
    
    return {
        "message": "Ride accepted successfully",
        "ride": ride
    }

@app.get("/api/v1/rides/{ride_id}/demo")
def get_ride_status_demo(ride_id: str):
    """Get ride status for demo"""
    
    if ride_id not in rides_db:
        return {"error": "Ride not found"}, 404
    
    ride = rides_db[ride_id]
    return ride

@app.get("/api/v1/rides")
def list_all_rides():
    """List all rides for debugging"""
    return {
        "total_rides": len(rides_db),
        "rides": list(rides_db.values())
    }

if __name__ == "__main__":
    import uvicorn
    print("Starting demo server...")
    print("Available endpoints:")
    print("  POST /api/v1/customer/rides/demo - Create ride")
    print("  GET  /api/v1/driver/rides/available/demo - Get available rides")
    print("  POST /api/v1/driver/rides/{ride_id}/accept/demo - Accept ride")
    print("  GET  /api/v1/rides/{ride_id}/demo - Get ride status")
    print("  GET  /api/v1/rides - List all rides (debug)")
    print()
    uvicorn.run(app, host="0.0.0.0", port=8001)