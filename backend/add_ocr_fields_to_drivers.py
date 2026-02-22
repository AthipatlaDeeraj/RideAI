"""
Migration script to add OCR fields to existing driver documents in MongoDB
"""

import asyncio
from motor.motor_asyncio import AsyncIOMotorClient
from datetime import datetime

# MongoDB connection
MONGO_URI = "mongodb://localhost:27017"
DATABASE_NAME = "ride_aggregator"

async def add_ocr_fields_to_drivers():
    """Add OCR verification fields to all existing driver documents"""
    
    client = AsyncIOMotorClient(MONGO_URI)
    db = client[DATABASE_NAME]
    users_collection = db.users
    
    print("="*70)
    print("OCR Fields Migration for Existing Drivers")
    print("="*70)
    
    # Find all drivers
    drivers = await users_collection.find({"role": "driver"}).to_list(None)
    
    if not drivers:
        print("\n⚠️  No drivers found in database")
        client.close()
        return
    
    print(f"\nFound {len(drivers)} driver(s) in database")
    
    # Check if any driver already has OCR fields
    drivers_with_ocr = 0
    drivers_without_ocr = 0
    
    for driver in drivers:
        if "ocr_status" in driver:
            drivers_with_ocr += 1
        else:
            drivers_without_ocr += 1
    
    print(f"  - Drivers with OCR fields: {drivers_with_ocr}")
    print(f"  - Drivers without OCR fields: {drivers_without_ocr}")
    
    if drivers_without_ocr == 0:
        print("\n✅ All drivers already have OCR fields!")
        client.close()
        return
    
    # Confirm migration
    print(f"\n📝 Will add OCR fields to {drivers_without_ocr} driver(s)")
    print("\nOCR fields to be added:")
    print("  - ocr_status: 'pending'")
    print("  - ocr_reason: null")
    print("  - ocr_ai_message: null")
    print("  - ocr_verified_at: null")
    print("  - ocr_extracted_text: null")
    print("  - ocr_confidence: null")
    
    # Perform migration
    print(f"\n🔄 Starting migration...")
    
    updated_count = 0
    
    for driver in drivers:
        # Skip if already has OCR fields
        if "ocr_status" in driver:
            continue
        
        # Add OCR fields
        update_result = await users_collection.update_one(
            {"_id": driver["_id"]},
            {
                "$set": {
                    "ocr_status": "pending",
                    "ocr_reason": None,
                    "ocr_ai_message": None,
                    "ocr_verified_at": None,
                    "ocr_extracted_text": None,
                    "ocr_confidence": None,
                    "updated_at": datetime.utcnow()
                }
            }
        )
        
        if update_result.modified_count > 0:
            updated_count += 1
            driver_name = driver.get("name", "Unknown")
            driver_phone = driver.get("phone", "Unknown")
            print(f"  ✓ Updated driver: {driver_name} ({driver_phone})")
    
    print(f"\n✅ Migration completed successfully!")
    print(f"   Updated {updated_count} driver document(s)")
    
    # Verify migration
    print("\n🔍 Verifying migration...")
    drivers_after = await users_collection.find({"role": "driver"}).to_list(None)
    
    all_have_ocr = True
    for driver in drivers_after:
        if "ocr_status" not in driver:
            all_have_ocr = False
            print(f"  ⚠️  Driver {driver.get('name')} still missing OCR fields")
    
    if all_have_ocr:
        print(f"  ✓ All {len(drivers_after)} drivers now have OCR fields")
    
    # Show sample updated driver
    if drivers_after:
        print("\n📄 Sample driver document after migration:")
        sample = drivers_after[0]
        print(f"  Name: {sample.get('name')}")
        print(f"  Phone: {sample.get('phone')}")
        print(f"  OCR Status: {sample.get('ocr_status')}")
        print(f"  OCR Reason: {sample.get('ocr_reason')}")
        print(f"  OCR AI Message: {sample.get('ocr_ai_message')}")
        print(f"  OCR Verified At: {sample.get('ocr_verified_at')}")
        print(f"  OCR Extracted Text: {sample.get('ocr_extracted_text')}")
        print(f"  OCR Confidence: {sample.get('ocr_confidence')}")
    
    print("\n" + "="*70)
    print("Migration Complete!")
    print("="*70)
    print("\nNext steps:")
    print("  1. Drivers can now upload their licenses")
    print("  2. Use POST /auth/sync-ocr-status/{driver_id} to sync verification")
    print("  3. Verified drivers can login successfully")
    
    client.close()

async def main():
    """Main function"""
    try:
        await add_ocr_fields_to_drivers()
    except Exception as e:
        print(f"\n❌ Error during migration: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(main())
