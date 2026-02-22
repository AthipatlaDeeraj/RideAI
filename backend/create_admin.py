
import asyncio
from motor.motor_asyncio import AsyncIOMotorClient
from app.utils.security import get_password_hash
from datetime import datetime

async def create_admin():
    # Connect to MongoDB
    client = AsyncIOMotorClient("mongodb://localhost:27017")
    db = client["ride_aggregator"]
    
    # Admin details
    phone = "+919999999999"
    password = "Admin@123"
    
    # Check if user exists
    existing_user = await db.users.find_one({"phone": phone})
    if existing_user:
        print(f"User with phone {phone} already exists.")
        # Update to admin role and reset password
        await db.users.update_one(
            {"phone": phone},
            {"$set": {
                "role": "admin", 
                "is_active": True,
                "password_hash": get_password_hash(password)
            }}
        )
        print("Updated role to admin and reset password.")
    else:
        # Create new admin user
        admin_user = {
            "phone": phone,
            "name": "Super Admin",
            "role": "admin",
            "password_hash": get_password_hash(password),
            "is_active": True,
            "is_verified": True,
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        }
        
        result = await db.users.insert_one(admin_user)
        print(f"Admin user created with ID: {result.inserted_id}")
        
    client.close()

if __name__ == "__main__":
    asyncio.run(create_admin())
