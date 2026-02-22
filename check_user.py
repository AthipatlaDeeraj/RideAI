
import asyncio
from motor.motor_asyncio import AsyncIOMotorClient

async def check_user():
    client = AsyncIOMotorClient("mongodb://localhost:27017")
    db = client["ride_aggregator"]
    user = await db.users.find_one({"phone": "+919999999999"})
    if user:
        print("User found:")
        print(f"ID: {user.get('_id')}")
        print(f"Phone: {user.get('phone')}")
        print(f"Role: {user.get('role')}")
        print(f"Is Active: {user.get('is_active')}")
    else:
        print("User not found")
    client.close()

if __name__ == "__main__":
    asyncio.run(check_user())
