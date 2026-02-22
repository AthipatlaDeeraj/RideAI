from datetime import datetime, timedelta
from motor.motor_asyncio import AsyncIOMotorDatabase
from bson import ObjectId
from typing import Optional, List, Dict, Any
from app.schemas.ride import RideRequest, RideStatus, Location, PaymentRequest
from app.services.pricing_service import PricingService
from app.utils.security import generate_otp
import asyncio
import json
from collections import defaultdict

class RideService:
    def __init__(self, db: "AsyncIOMotorDatabase"):  # type: ignore
        self.db = db
        self.pricing_service = PricingService()
        # In-memory store for active ride requests (in production, use Redis)
        self.active_ride_requests: Dict[str, List[str]] = defaultdict(list)
        # WebSocket connections for real-time notifications
        self.driver_connections: Dict[str, Any] = {}
        self.customer_connections: Dict[str, Any] = {}
    
    async def create_ride_estimate(self, ride_request: RideRequest) -> dict:
        """Generate fare estimate for a ride"""
        distance_km = self.pricing_service.calculate_distance(
            ride_request.pickup_location,
            ride_request.dropoff_location
        )
        duration_minutes = self.pricing_service.estimate_duration(distance_km)
        
        fare_details = self.pricing_service.calculate_fare(
            distance_km,
            duration_minutes,
            ride_request.ride_type.value
        )
        
        return {
            "distance_km": distance_km,
            "duration_minutes": duration_minutes,
            "estimated_arrival_time": duration_minutes + 5,  # Add driver arrival time
            **fare_details
        }
    
    async def create_ride(self, customer_id: str, ride_request: RideRequest) -> dict:
        """Create a new ride request"""
        estimate = await self.create_ride_estimate(ride_request)
        
        ride_data = {
            "customer_id": ObjectId(customer_id),
            "driver_id": None,
            "pickup_location": {
                "address": ride_request.pickup_location.address,
                "coordinates": [
                    ride_request.pickup_location.longitude,
                    ride_request.pickup_location.latitude
                ]
            },
            "dropoff_location": {
                "address": ride_request.dropoff_location.address,
                "coordinates": [
                    ride_request.dropoff_location.longitude,
                    ride_request.dropoff_location.latitude
                ]
            },
            "ride_type": ride_request.ride_type.value,
            "status": RideStatus.SEARCHING_DRIVER.value,
            "distance_km": estimate["distance_km"],
            "duration_minutes": estimate["duration_minutes"],
            "fare": estimate["total_fare"],
            "fare_details": estimate,
            "passenger_count": ride_request.passenger_count,
            "notes": ride_request.notes,
            "otp": generate_otp(),
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        }
        
        result = await self.db.rides.insert_one(ride_data)
        ride_data["_id"] = result.inserted_id
        
        # Start background task to find and notify nearby drivers
        asyncio.create_task(self.find_and_notify_drivers(str(result.inserted_id), ride_request.pickup_location))
        
        return ride_data
    
    async def find_and_notify_drivers(self, ride_id: str, pickup_location: Location):
        """Find nearby available drivers and send ride requests"""
        try:
            # Find drivers within 5km radius who are online and verified
            nearby_drivers = await self.db.users.find({
                "role": "driver",
                "is_verified": True,
                "status": "online",
                "current_location.coordinates": {
                    "$near": {
                        "$geometry": {
                            "type": "Point",
                            "coordinates": [pickup_location.longitude, pickup_location.latitude]
                        },
                        "$maxDistance": 5000  # 5km radius
                    }
                }
            }).limit(10).to_list(length=10)
            
            if not nearby_drivers:
                # No drivers available, update ride status
                await self.db.rides.update_one(
                    {"_id": ObjectId(ride_id)},
                    {"$set": {"status": RideStatus.CANCELLED.value, "cancellation_reason": "No drivers available"}}
                )
                return
            
            # Get ride details for notification
            ride = await self.get_ride_by_id(ride_id)
            if not ride:
                return
                
            # Add drivers to active request list
            driver_ids = [str(driver["_id"]) for driver in nearby_drivers]
            self.active_ride_requests[ride_id] = driver_ids
            
            # Send notifications to all nearby drivers
            for driver in nearby_drivers:
                driver_id = str(driver["_id"])
                await self.notify_driver_of_ride_request(driver_id, ride)
                
            # Set timeout to cancel if no driver accepts within 2 minutes
            asyncio.create_task(self.handle_ride_timeout(ride_id, 120))
            
        except Exception as e:
            print(f"Error finding drivers for ride {ride_id}: {e}")
            
    async def notify_driver_of_ride_request(self, driver_id: str, ride: dict):
        """Send ride request notification to a specific driver"""
        # In production, this would send WebSocket notification or push notification
        notification = {
            "type": "ride_request",
            "ride_id": str(ride["_id"]),
            "pickup_location": ride["pickup_location"],
            "dropoff_location": ride["dropoff_location"], 
            "estimated_fare": ride.get("fare"),
            "distance_km": ride.get("distance_km"),
            "customer_name": "Customer",  # Would get from customer data
            "expires_at": datetime.utcnow().timestamp() + 30  # 30 seconds to respond
        }
        
        # Store notification for driver to retrieve
        await self.db.driver_notifications.insert_one({
            "driver_id": ObjectId(driver_id),
            "notification": notification,
            "created_at": datetime.utcnow(),
            "expires_at": datetime.utcnow() + timedelta(seconds=30)
        })
        
    async def handle_ride_timeout(self, ride_id: str, timeout_seconds: int):
        """Cancel ride if no driver accepts within timeout"""
        await asyncio.sleep(timeout_seconds)
        
        # Check if ride is still searching
        ride = await self.db.rides.find_one({"_id": ObjectId(ride_id)})
        if ride and ride["status"] == RideStatus.SEARCHING_DRIVER.value:
            await self.db.rides.update_one(
                {"_id": ObjectId(ride_id)},
                {
                    "$set": {
                        "status": RideStatus.CANCELLED.value,
                        "cancellation_reason": "No driver accepted the ride",
                        "cancelled_at": datetime.utcnow()
                    }
                }
            )
            # Remove from active requests
            if ride_id in self.active_ride_requests:
                del self.active_ride_requests[ride_id]
    
    async def accept_ride(self, ride_id: str, driver_id: str) -> dict:
        """Driver accepts a ride - implements single acceptance logic"""
        ride = await self.db.rides.find_one({"_id": ObjectId(ride_id)})
        if not ride:
            raise ValueError("Ride not found")
        
        if ride["status"] != RideStatus.SEARCHING_DRIVER.value:
            raise ValueError("Ride is not available for acceptance")
            
        # Check if driver is in the list of notified drivers
        if ride_id in self.active_ride_requests and driver_id not in self.active_ride_requests[ride_id]:
            raise ValueError("You are not eligible to accept this ride")
        
        # Atomic update - only one driver can accept
        update_result = await self.db.rides.update_one(
            {"_id": ObjectId(ride_id), "status": RideStatus.SEARCHING_DRIVER.value},
            {
                "$set": {
                    "driver_id": ObjectId(driver_id),
                    "status": RideStatus.DRIVER_ASSIGNED.value,
                    "accepted_at": datetime.utcnow(),
                    "updated_at": datetime.utcnow()
                }
            }
        )
        
        if update_result.modified_count == 0:
            raise ValueError("Ride already accepted by another driver")
        
        # Remove ride request from other drivers
        if ride_id in self.active_ride_requests:
            await self.clear_ride_notifications(ride_id, self.active_ride_requests[ride_id])
            del self.active_ride_requests[ride_id]
        
        # Update driver status
        await self.db.users.update_one(
            {"_id": ObjectId(driver_id)},
            {"$set": {"status": "on_ride"}}
        )
        
        # Notify customer that driver has been assigned
        await self.notify_customer_driver_assigned(ride_id)
        
        updated_ride = await self.get_ride_by_id(ride_id)
        if not updated_ride:
            raise ValueError("Failed to retrieve updated ride")
        return updated_ride
        
    async def clear_ride_notifications(self, ride_id: str, driver_ids: List[str]):
        """Clear ride notifications for drivers who didn't accept"""
        await self.db.driver_notifications.delete_many({
            "driver_id": {"$in": [ObjectId(driver_id) for driver_id in driver_ids]},
            "notification.ride_id": ride_id
        })
        
    async def notify_customer_driver_assigned(self, ride_id: str):
        """Notify customer that a driver has been assigned"""
        # In production, send WebSocket/push notification to customer
        pass
    
    async def start_ride(self, ride_id: str, otp: str) -> dict:
        """Start a ride with OTP verification"""
        ride = await self.db.rides.find_one({"_id": ObjectId(ride_id)})
        if not ride:
            raise ValueError("Ride not found")
        
        if ride["otp"] != otp:
            raise ValueError("Invalid OTP")
        
        if ride["status"] != RideStatus.DRIVER_ASSIGNED.value:
            raise ValueError("Cannot start ride in current status")
        
        await self.db.rides.update_one(
            {"_id": ObjectId(ride_id)},
            {
                "$set": {
                    "status": RideStatus.IN_PROGRESS.value,
                    "started_at": datetime.utcnow(),
                    "updated_at": datetime.utcnow()
                }
            }
        )
        
        updated_ride = await self.get_ride_by_id(ride_id)
        if not updated_ride:
            raise ValueError("Failed to retrieve updated ride")
        return updated_ride
    
    async def complete_ride(self, ride_id: str) -> dict:
        """Complete a ride"""
        ride = await self.db.rides.find_one({"_id": ObjectId(ride_id)})
        if not ride:
            raise ValueError("Ride not found")
        
        if ride["status"] != RideStatus.IN_PROGRESS.value:
            raise ValueError("Ride is not in progress")
        
        await self.db.rides.update_one(
            {"_id": ObjectId(ride_id)},
            {
                "$set": {
                    "status": RideStatus.COMPLETED.value,
                    "completed_at": datetime.utcnow(),
                    "updated_at": datetime.utcnow()
                }
            }
        )
        
        # Update customer and driver ride counts
        await self.db.users.update_one(
            {"_id": ride["customer_id"]},
            {"$inc": {"total_rides": 1}}
        )
        
        # Update driver status back to online
        if ride.get("driver_id"):
            await self.db.users.update_one(
                {"_id": ride["driver_id"]},
                {"$inc": {"total_rides": 1}, "$set": {"status": "online"}}
            )
        
        updated_ride = await self.get_ride_by_id(ride_id)
        if not updated_ride:
            raise ValueError("Failed to retrieve updated ride")
        return updated_ride
    
    async def cancel_ride(self, ride_id: str, cancelled_by: str, reason: str) -> dict:
        """Cancel a ride"""
        ride = await self.db.rides.find_one({"_id": ObjectId(ride_id)})
        if not ride:
            raise ValueError("Ride not found")
        
        if ride["status"] in [RideStatus.COMPLETED.value, RideStatus.CANCELLED.value]:
            raise ValueError("Cannot cancel completed or already cancelled ride")
        
        await self.db.rides.update_one(
            {"_id": ObjectId(ride_id)},
            {
                "$set": {
                    "status": RideStatus.CANCELLED.value,
                    "cancelled_by": cancelled_by,
                    "cancellation_reason": reason,
                    "cancelled_at": datetime.utcnow(),
                    "updated_at": datetime.utcnow()
                }
            }
        )
        
        updated_ride = await self.get_ride_by_id(ride_id)
        if not updated_ride:
            raise ValueError("Failed to retrieve updated ride")
        return updated_ride
    
    async def get_ride_by_id(self, ride_id: str) -> Optional[dict]:
        """Get ride by ID with populated driver and customer info"""
        pipeline = [
            {"$match": {"_id": ObjectId(ride_id)}},
            {
                "$lookup": {
                    "from": "users",
                    "localField": "driver_id",
                    "foreignField": "_id",
                    "as": "driver_info"
                }
            },
            {
                "$lookup": {
                    "from": "vehicles",
                    "localField": "driver_id",
                    "foreignField": "driver_id",
                    "as": "vehicle_info"
                }
            },
            {
                "$addFields": {
                    "driver_info": {"$arrayElemAt": ["$driver_info", 0]},
                    "vehicle_info": {"$arrayElemAt": ["$vehicle_info", 0]}
                }
            }
        ]
        
        cursor = self.db.rides.aggregate(pipeline)
        rides = await cursor.to_list(length=1)
        return rides[0] if rides else None
    
    async def get_user_rides(self, user_id: str, role: str, limit: int = 30) -> List[dict]:
        """Get rides for a user (customer or driver)"""
        query = {}
        if role == "customer":
            query["customer_id"] = ObjectId(user_id)
        elif role == "driver":
            query["driver_id"] = ObjectId(user_id)
        
        cursor = self.db.rides.find(query).sort("created_at", -1).limit(limit)
        rides = await cursor.to_list(length=limit)
        return rides
    
    async def rate_ride(self, ride_id: str, rating: int, feedback: Optional[str], rated_by: str):
        """Rate a completed ride"""
        ride = await self.db.rides.find_one({"_id": ObjectId(ride_id)})
        if not ride:
            raise ValueError("Ride not found")
        
        if ride["status"] != RideStatus.COMPLETED.value:
            raise ValueError("Can only rate completed rides")
        
        # Update ride with rating
        await self.db.rides.update_one(
            {"_id": ObjectId(ride_id)},
            {
                "$set": {
                    f"rating_{rated_by}": rating,
                    f"feedback_{rated_by}": feedback,
                    "updated_at": datetime.utcnow()
                }
            }
        )
        
        # Update driver average rating
        if rated_by == "customer" and ride.get("driver_id"):
            await self.update_driver_rating(str(ride["driver_id"]))
    
    async def update_driver_rating(self, driver_id: str):
        """Recalculate driver's average rating"""
        pipeline = [
            {"$match": {"driver_id": ObjectId(driver_id), "rating_customer": {"$exists": True}}},
            {"$group": {"_id": None, "avg_rating": {"$avg": "$rating_customer"}}}
        ]
        
        cursor = self.db.rides.aggregate(pipeline)
        result = await cursor.to_list(length=1)
        
        if result:
            avg_rating = round(result[0]["avg_rating"], 2)
            await self.db.users.update_one(
                {"_id": ObjectId(driver_id)},
                {"$set": {"rating": avg_rating}}
            )

    async def process_payment(self, ride_id: str, payment_request: PaymentRequest) -> dict:
        """Process payment for a completed ride"""
        ride = await self.db.rides.find_one({"_id": ObjectId(ride_id)})
        if not ride:
            raise ValueError("Ride not found")
            
        if ride["status"] != RideStatus.COMPLETED.value:
            raise ValueError("Can only pay for completed rides")
            
        if payment_request.amount != ride.get("fare"):
            raise ValueError("Payment amount does not match ride fare")
        
        # In production, integrate with payment gateway (Stripe, Razorpay, etc.)
        payment_successful = await self.process_payment_gateway(payment_request)
        
        if payment_successful:
            await self.db.rides.update_one(
                {"_id": ObjectId(ride_id)},
                {
                    "$set": {
                        "status": RideStatus.PAID.value,
                        "payment_method": payment_request.payment_method.value,
                        "paid_at": datetime.utcnow(),
                        "updated_at": datetime.utcnow()
                    }
                }
            )
            
            # Update driver earnings
            driver_commission = payment_request.amount * 0.8  # 80% to driver, 20% platform fee
            if ride.get("driver_id"):
                await self.db.users.update_one(
                    {"_id": ride["driver_id"]},
                    {"$inc": {"total_earnings": driver_commission}}
                )
            
            return {"status": "success", "message": "Payment processed successfully"}
        else:
            raise ValueError("Payment processing failed")
    
    async def process_payment_gateway(self, payment_request: PaymentRequest) -> bool:
        """Mock payment gateway integration"""
        # Simulate payment processing delay
        await asyncio.sleep(1)
        
        # In production, implement actual payment gateway logic
        if payment_request.payment_method == "wallet":
            # Check wallet balance and deduct
            pass
        elif payment_request.payment_method == "card":
            # Process card payment via Stripe/Razorpay
            pass
        elif payment_request.payment_method == "qr_code":
            # Process UPI payment
            pass
        
        return True  # Simulate successful payment
    
    async def get_driver_notifications(self, driver_id: str) -> List[dict]:
        """Get pending ride notifications for driver"""
        notifications = await self.db.driver_notifications.find({
            "driver_id": ObjectId(driver_id),
            "expires_at": {"$gte": datetime.utcnow()}
        }).sort("created_at", -1).to_list(length=10)
        
        return [notif["notification"] for notif in notifications]
    
    async def update_driver_location(self, driver_id: str, latitude: float, longitude: float):
        """Update driver's current location"""
        await self.db.users.update_one(
            {"_id": ObjectId(driver_id)},
            {
                "$set": {
                    "current_location": {
                        "type": "Point",
                        "coordinates": [longitude, latitude]
                    },
                    "last_location_update": datetime.utcnow()
                }
            }
        )
    
    async def set_driver_online(self, driver_id: str, is_online: bool = True):
        """Set driver online/offline status"""
        status = "online" if is_online else "offline"
        await self.db.users.update_one(
            {"_id": ObjectId(driver_id)},
            {"$set": {"status": status, "last_seen": datetime.utcnow()}}
        )
