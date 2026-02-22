import asyncio
import sys
from pathlib import Path
from motor.motor_asyncio import AsyncIOMotorClient

# Add backend directory to path
sys.path.insert(0, str(Path(__file__).parent / "backend"))

from app.config import settings

async def get_customer():
    client = AsyncIOMotorClient(settings.MONGODB_URL)
    db = client[settings.MONGODB_DB_NAME]
    
    customer = await db.users.find_one({"role": "customer"})
    
    if customer:
        phone = customer["phone"]
        password = phone[-6:]
        print(f"\nVALID CUSTOMER CREDENTIALS FOUND:")
        print(f"Phone: {phone}")
        print(f"Password: {password}")
        print(f"Name: {customer['name']}")
        print(f"Role: {customer['role']}")
    else:
        print("No customers found in database.")
        
    client.close()

if __name__ == "__main__":
    asyncio.run(get_customer())
