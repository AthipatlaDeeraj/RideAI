
import asyncio
from motor.motor_asyncio import AsyncIOMotorClient
import json
import sys
from pathlib import Path

# Add backend directory to path
sys.path.insert(0, str(Path(__file__).parent))
from app.config import settings

async def verify_data():
    client = AsyncIOMotorClient(settings.MONGODB_URL)
    db = client[settings.MONGODB_DB_NAME]
    
    stats = {
        "users": await db.users.count_documents({}),
        "customers": await db.users.count_documents({"role": "customer"}),
        "drivers": await db.users.count_documents({"role": "driver"}),
        "rides": await db.rides.count_documents({}),
        "active_rides": await db.rides.count_documents({"status": {"$in": ["searching_driver", "driver_assigned", "in_progress"]}}),
        "vehicles": await db.vehicles.count_documents({}),
        "support_tickets": await db.support_tickets.count_documents({}),
        "safety_incidents": await db.safety_incidents.count_documents({})
    }
    
    print(json.dumps(stats, indent=2))
    client.close()

if __name__ == "__main__":
    asyncio.run(verify_data())
