"""
Script to inspect MongoDB database schema
Shows all collections and their document structures
"""

import asyncio
from motor.motor_asyncio import AsyncIOMotorClient
from pprint import pprint
from collections import defaultdict

# MongoDB connection
MONGO_URI = "mongodb://localhost:27017"
DATABASE_NAME = "ride_aggregator"

async def get_collection_schema(collection):
    """Get all unique fields from a collection"""
    fields = set()
    
    # Sample some documents to find all fields
    async for doc in collection.find().limit(100):
        fields.update(doc.keys())
    
    return sorted(fields)

async def get_sample_document(collection):
    """Get a sample document from collection"""
    return await collection.find_one()

async def get_collection_stats(collection):
    """Get statistics about a collection"""
    count = await collection.count_documents({})
    return {
        "document_count": count,
        "estimated_size": f"{count} documents"
    }

async def inspect_database():
    """Inspect entire database"""
    client = AsyncIOMotorClient(MONGO_URI)
    db = client[DATABASE_NAME]
    
    print("="*70)
    print(f"DATABASE SCHEMA INSPECTION: {DATABASE_NAME}")
    print("="*70)
    
    # Get all collections
    collections = await db.list_collection_names()
    
    if not collections:
        print("\n⚠️  No collections found in database")
        print("Database might be empty or not yet initialized")
        return
    
    print(f"\nFound {len(collections)} collection(s):")
    for col_name in collections:
        print(f"  - {col_name}")
    
    # Inspect each collection
    for col_name in collections:
        collection = db[col_name]
        
        print("\n" + "="*70)
        print(f"COLLECTION: {col_name}")
        print("="*70)
        
        # Get stats
        stats = await get_collection_stats(collection)
        print(f"\n📊 Statistics:")
        print(f"   Documents: {stats['document_count']}")
        
        # Get schema (unique fields)
        fields = await get_collection_schema(collection)
        print(f"\n📋 Fields ({len(fields)}):")
        for field in fields:
            print(f"   - {field}")
        
        # Show sample document
        sample = await get_sample_document(collection)
        if sample:
            print(f"\n📄 Sample Document:")
            # Convert ObjectId to string for pretty printing
            if '_id' in sample:
                sample['_id'] = str(sample['_id'])
            if 'vehicle_id' in sample and sample['vehicle_id']:
                sample['vehicle_id'] = str(sample['vehicle_id'])
            if 'driver_id' in sample and sample['driver_id']:
                sample['driver_id'] = str(sample['driver_id'])
            if 'customer_id' in sample and sample['customer_id']:
                sample['customer_id'] = str(sample['customer_id'])
            
            pprint(sample, indent=2, width=70)
    
    print("\n" + "="*70)
    print("SCHEMA INSPECTION COMPLETE")
    print("="*70)
    
    client.close()

async def show_collection_details(collection_name):
    """Show detailed info about a specific collection"""
    client = AsyncIOMotorClient(MONGO_URI)
    db = client[DATABASE_NAME]
    collection = db[collection_name]
    
    print(f"\n🔍 Detailed view of collection: {collection_name}")
    print("="*70)
    
    count = await collection.count_documents({})
    print(f"Total documents: {count}")
    
    if count > 0:
        print(f"\nShowing up to 5 sample documents:\n")
        i = 1
        async for doc in collection.find().limit(5):
            print(f"\n--- Document {i} ---")
            if '_id' in doc:
                doc['_id'] = str(doc['_id'])
            pprint(doc, indent=2, width=70)
            i += 1
    
    client.close()

async def show_indexes():
    """Show all indexes in the database"""
    client = AsyncIOMotorClient(MONGO_URI)
    db = client[DATABASE_NAME]
    
    print("\n📇 DATABASE INDEXES")
    print("="*70)
    
    collections = await db.list_collection_names()
    
    for col_name in collections:
        collection = db[col_name]
        indexes = await collection.index_information()
        
        print(f"\n{col_name}:")
        for idx_name, idx_info in indexes.items():
            keys = idx_info.get('key', [])
            unique = idx_info.get('unique', False)
            print(f"  - {idx_name}: {keys}" + (" [UNIQUE]" if unique else ""))
    
    client.close()

async def main():
    """Main function"""
    print("\n" + "="*70)
    print("MongoDB Schema Inspector")
    print("="*70)
    print(f"Database: {DATABASE_NAME}")
    print(f"Connection: {MONGO_URI}")
    
    try:
        # Full schema inspection
        await inspect_database()
        
        # Show indexes
        await show_indexes()
        
        print("\n✅ Schema inspection completed successfully!")
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        print("\nMake sure MongoDB is running and accessible")

if __name__ == "__main__":
    asyncio.run(main())
