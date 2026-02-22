from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase
from typing import Optional
from app.config import settings
import logging

logger = logging.getLogger(__name__)

class Database:
    client: Optional[AsyncIOMotorClient] = None  # type: ignore
    db: Optional[AsyncIOMotorDatabase] = None  # type: ignore

db = Database()

async def connect_to_mongo():
    """Connect to MongoDB"""
    try:
        logger.info("Connecting to MongoDB...")
        db.client = AsyncIOMotorClient(settings.MONGODB_URL)
        if db.client is not None:
            db.db = db.client[settings.MONGODB_DB_NAME]  # type: ignore
        
        # Test connection
        if db.client:
            await db.client.admin.command('ping')
        logger.info(f"Successfully connected to MongoDB: {settings.MONGODB_DB_NAME}")
        
        # Create indexes
        await create_indexes()
        
    except Exception as e:
        logger.error(f"Failed to connect to MongoDB: {e}")
        raise

async def close_mongo_connection():
    """Close MongoDB connection"""
    try:
        if db.client:
            db.client.close()
            logger.info("MongoDB connection closed")
    except Exception as e:
        logger.error(f"Error closing MongoDB connection: {e}")

async def create_indexes():
    """Create database indexes for better performance"""
    try:
        if db.db is None:
            raise RuntimeError("Database not initialized")
            
        # Users collection indexes
        await db.db.users.create_index("phone", unique=True)
        await db.db.users.create_index("role")
        
        # Rides collection indexes
        await db.db.rides.create_index("customer_id")
        await db.db.rides.create_index("driver_id")
        await db.db.rides.create_index("status")
        await db.db.rides.create_index("created_at")
        await db.db.rides.create_index([("pickup_location.coordinates", "2dsphere")])
        await db.db.rides.create_index([("dropoff_location.coordinates", "2dsphere")])
        
        # Payments collection indexes
        await db.db.payments.create_index("ride_id")
        await db.db.payments.create_index("user_id")
        await db.db.payments.create_index("status")
        
        # Vehicles collection indexes
        await db.db.vehicles.create_index("driver_id")
        await db.db.vehicles.create_index("registration_number", unique=True)
        
        # Notifications collection indexes
        await db.db.notifications.create_index("user_id")
        await db.db.notifications.create_index("created_at")
        
        logger.info("Database indexes created successfully")
    except Exception as e:
        logger.error(f"Error creating indexes: {e}")

def get_database() -> AsyncIOMotorDatabase:  # type: ignore
    """Get database instance"""
    if db.db is None:
        raise RuntimeError("Database not initialized")
    return db.db
