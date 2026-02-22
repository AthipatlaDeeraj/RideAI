"""
MongoDB database connection for OCR service
"""
from motor.motor_asyncio import AsyncIOMotorClient
from .config import MONGODB_URI, MONGODB_DB_NAME


class Database:
    """MongoDB database singleton"""
    client: AsyncIOMotorClient = None
    db = None


# Database instance
database = Database()


async def get_database():
    """Get database instance"""
    return database.db


async def connect_to_mongo():
    """Connect to MongoDB"""
    print(f"[DATABASE] Connecting to MongoDB: {MONGODB_URI}")
    database.client = AsyncIOMotorClient(MONGODB_URI)
    database.db = database.client[MONGODB_DB_NAME]
    print(f"[DATABASE] Connected to database: {MONGODB_DB_NAME}")


async def close_mongo_connection():
    """Close MongoDB connection"""
    print("[DATABASE] Closing MongoDB connection")
    database.client.close()
