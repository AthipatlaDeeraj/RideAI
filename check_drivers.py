import asyncio
from motor.motor_asyncio import AsyncIOMotorClient
import sys
import os

# Add the current directory to sys.path to find 'app'
sys.path.append(os.path.join(os.getcwd(), 'backend'))

from app.config import settings

async def check_drivers():
    client = AsyncIOMotorClient(settings.MONGODB_URL)
    db = client[settings.MONGODB_DB_NAME]
    
    drivers = await db.users.find({"role": "driver"}).to_list(length=100)
    print(f"Total drivers found: {len(drivers)}")
    for d in drivers:
        print(f"Name: {d.get('name')}, Verified: {d.get('is_verified')}, Rejection Reason: {d.get('rejection_reason')}")
    
    client.close()

if __name__ == "__main__":
    asyncio.run(check_drivers())
