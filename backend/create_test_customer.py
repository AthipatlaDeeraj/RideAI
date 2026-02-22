
import asyncio
import sys
from pathlib import Path

# Add backend directory to path
backend_dir = Path(__file__).parent / "backend"
sys.path.insert(0, str(backend_dir))

from motor.motor_asyncio import AsyncIOMotorClient
from app.utils.security import get_password_hash
from datetime import datetime

async def create_test_customer():
    # Connect to MongoDB
    client = AsyncIOMotorClient("mongodb://localhost:27017")
    db = client["ride_aggregator"]
    
    # Customer details
    phone = "+1234567890"
    password = "password123"
    
    # Check if user exists
    existing_user = await db.users.find_one({"phone": phone})
    if existing_user:
        await db.users.delete_one({"phone": phone})
        print(f"Deleted existing user with phone {phone}")

    # Create new customer
    customer = {
        "name": "Test Customer",
        "phone": phone,
        "role": "customer",
        "password_hash": get_password_hash(password),
        "is_active": True,
        "is_verified": True,
        "created_at": datetime.utcnow(),
        "updated_at": datetime.utcnow()
    }
    
    result = await db.users.insert_one(customer)
    print(f"Test Customer created with ID: {result.inserted_id}")
        
    client.close()

if __name__ == "__main__":
    asyncio.run(create_test_customer())
