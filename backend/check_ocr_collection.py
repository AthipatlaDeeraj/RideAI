"""
Check ocr_results collection in MongoDB
"""
import asyncio
from motor.motor_asyncio import AsyncIOMotorClient

MONGODB_URI = "mongodb://localhost:27017"
DB_NAME = "ride_aggregator"


async def check_ocr_collection():
    """Check OCR results collection"""
    client = AsyncIOMotorClient(MONGODB_URI)
    db = client[DB_NAME]
    ocr_collection = db["ocr_results"]
    
    # Count documents
    count = await ocr_collection.count_documents({})
    print(f"\n=== OCR Results Collection ===")
    print(f"Total OCR results: {count}")
    
    # Get all ocr results
    cursor = ocr_collection.find({}).sort("created_at", -1)
    results = await cursor.to_list(length=10)
    
    print(f"\n=== Recent OCR Results ===")
    for ocr in results:
        print(f"\nDriver ID: {ocr['driver_id']}")
        print(f"  Status: {ocr.get('status')}")
        print(f"  Reason: {ocr.get('reason', 'N/A')}")
        print(f"  Confidence: {ocr.get('confidence', 0)}%")
        print(f"  Created: {ocr.get('created_at')}")
        ai_msg = ocr.get('ai_message', '')
        if ai_msg:
            print(f"  AI Message: {ai_msg[:80]}...")
    
    client.close()


if __name__ == "__main__":
    asyncio.run(check_ocr_collection())
