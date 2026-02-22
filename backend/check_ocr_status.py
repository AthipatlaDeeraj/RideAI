from motor.motor_asyncio import AsyncIOMotorClient
import asyncio

async def check_drivers():
    client = AsyncIOMotorClient('mongodb://localhost:27017')
    db = client['ride_aggregator']
    
    drivers = await db.users.find({'role': 'driver'}).sort('_id', -1).limit(5).to_list(5)
    
    print("\n=== Recent Drivers OCR Status ===")
    for d in drivers:
        print(f"\nDriver: {d.get('name')}")
        print(f"  ID: {d['_id']}")
        print(f"  Phone: {d.get('phone')}")
        print(f"  OCR Status: {d.get('ocr_status', 'NOT SET')}")
        print(f"  OCR Reason: {d.get('ocr_reason', 'N/A')}")
        ai_msg = d.get('ocr_ai_message', 'N/A')
        if ai_msg and ai_msg != 'N/A':
            print(f"  OCR AI Message: {ai_msg[:80]}...")
        else:
            print(f"  OCR AI Message: {ai_msg}")
    
    client.close()

asyncio.run(check_drivers())
