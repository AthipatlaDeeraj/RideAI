import asyncio
from motor.motor_asyncio import AsyncIOMotorClient
import sys
import os

# Add backend to path to use settings if possible, but let's just use hardcoded for quick check
MONGODB_URL = "mongodb://localhost:27017"
MONGODB_DB_NAME = "ride_aggregator"

async def check():
    client = AsyncIOMotorClient(MONGODB_URL)
    db = client[MONGODB_DB_NAME]
    
    users_count = await db.users.count_documents({})
    rides_count = await db.rides.count_documents({})
    completed_rides = await db.rides.count_documents({"status": "completed"})
    active_rides = await db.rides.count_documents({"status": {"$in": ["searching_driver", "driver_assigned", "in_progress"]}})
    cancelled_rides = await db.rides.count_documents({"status": "cancelled"})
    
    print("========================================")
    print(f"Database: {MONGODB_DB_NAME}")
    print(f"Total Users: {users_count}")
    print(f"Total Rides: {rides_count}")
    print(f"  - Completed: {completed_rides}")
    print(f"  - Active: {active_rides}")
    print(f"  - Cancelled: {cancelled_rides}")
    print("========================================")
    
    # Check for admin
    admin = await db.users.find_one({"role": "admin"})
    print(f"Admin user exists: {admin is not None}")
    if admin:
        print(f"Admin phone: {admin.get('phone')}")

if __name__ == "__main__":
    asyncio.run(check())
