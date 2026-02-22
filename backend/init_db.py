"""
Database initialization script
Creates admin user and necessary directories
"""
import asyncio
from motor.motor_asyncio import AsyncIOMotorClient
from passlib.context import CryptContext
from datetime import datetime
import os
from pathlib import Path

# Password hashing
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# MongoDB configuration
MONGODB_URL = "mongodb://localhost:27017"
DB_NAME = "ride_aggregator"

async def init_database():
    """Initialize database with admin user and create directories"""
    
    # Create uploads directory
    upload_dir = Path("uploads/profile_photos")
    upload_dir.mkdir(parents=True, exist_ok=True)
    print(f"✅ Created directory: {upload_dir}")
    
    # Connect to MongoDB
    client = AsyncIOMotorClient(MONGODB_URL)
    db = client[DB_NAME]
    
    try:
        # Check if admin exists
        existing_admin = await db.users.find_one({"role": "admin"})
        
        if existing_admin:
            print("⚠️  Admin user already exists")
            print(f"   Phone: {existing_admin['phone']}")
        else:
            # Create admin user
            admin_doc = {
                "phone": "+919999999999",
                "name": "Admin User",
                "role": "admin",
                "password_hash": pwd_context.hash("admin123"),
                "is_active": True,
                "is_verified": True,
                "created_at": datetime.utcnow(),
                "updated_at": datetime.utcnow(),
                "total_rides": 0,
                "rating": None
            }
            
            result = await db.users.insert_one(admin_doc)
            print("✅ Admin user created successfully")
            print(f"   Phone: +919999999999")
            print(f"   Password: admin123")
            print(f"   User ID: {result.inserted_id}")
        
        # Create indexes
        print("\n📊 Creating database indexes...")
        await db.users.create_index("phone", unique=True)
        await db.users.create_index("role")
        await db.rides.create_index("customer_id")
        await db.rides.create_index("driver_id")
        await db.rides.create_index("status")
        await db.rides.create_index([("pickup_location.coordinates", "2dsphere")])
        await db.rides.create_index([("dropoff_location.coordinates", "2dsphere")])
        await db.vehicles.create_index("driver_id")
        await db.vehicles.create_index("registration_number", unique=True)
        print("✅ Database indexes created")
        
        print("\n🎉 Database initialization complete!")
        print("\n📝 Next steps:")
        print("   1. Start the server: python -m app.main")
        print("   2. Test admin login with phone: +919999999999, password: admin123")
        print("   3. Register customers and drivers via API")
        
    except Exception as e:
        print(f"❌ Error: {e}")
    finally:
        client.close()

if __name__ == "__main__":
    asyncio.run(init_database())
