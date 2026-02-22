"""
Populate sample user data in MongoDB for testing User Management page.
Run this script to add sample customers and drivers to the database.
"""
import asyncio
import sys
from pathlib import Path

# Add backend directory to path
backend_dir = Path(__file__).parent / "backend"
sys.path.insert(0, str(backend_dir))

from motor.motor_asyncio import AsyncIOMotorClient
from app.config import settings
from app.utils.security import get_password_hash
from datetime import datetime, timedelta
import random

# Sample Indian names
FIRST_NAMES = [
    "Amit", "Priya", "Raj", "Sneha", "Vikram", "Anjali", "Arjun", "Divya",
    "Karan", "Pooja", "Rahul", "Neha", "Sanjay", "Ritu", "Aditya", "Kavya",
    "Rohan", "Meera", "Varun", "Swati", "Nikhil", "Anita", "Manish", "Deepa"
]

LAST_NAMES = [
    "Sharma", "Patel", "Singh", "Kumar", "Reddy", "Nair", "Gupta", "Verma",
    "Iyer", "Chopra", "Malhotra", "Desai", "Joshi", "Rao", "Mehta", "Agarwal"
]

async def populate_users():
    """Populate the database with sample customer and driver data"""
    # Connect to MongoDB
    client = AsyncIOMotorClient(settings.MONGODB_URL)
    # Extract database name from URL or use default
    db_name = settings.MONGODB_URL.split("/")[-1].split("?")[0] if "/" in settings.MONGODB_URL else "ride_aggregator"
    db = client[db_name]
    
    print(f"Connected to MongoDB: {db_name}")
    
    # Check if users already exist
    existing_count = await db.users.count_documents({"role": {"$in": ["customer", "driver"]}})
    if existing_count > 50:
        print(f"Database already has {existing_count} users. Skipping population.")
        return
    
    users_to_create = []
    
    # Generate 30 customers
    print("Generating 30 sample customers...")
    for i in range(30):
        first_name = random.choice(FIRST_NAMES)
        last_name = random.choice(LAST_NAMES)
        phone_number = f"+91{random.randint(7000000000, 9999999999)}"
        
        customer = {
            "name": f"{first_name} {last_name}",
            "phone": phone_number,
            "email": f"{first_name.lower()}.{last_name.lower()}{i}@example.com" if random.random() > 0.3 else None,
            "role": "customer",
            "password_hash": get_password_hash(phone_number[-6:]),  # Last 6 digits as password
            "is_active": random.choice([True, True, True, False]),  # 75% active
            "is_verified": True,
            "total_rides": random.randint(0, 50),
            "rating": round(random.uniform(3.5, 5.0), 1) if random.random() > 0.2 else None,
            "created_at": datetime.utcnow() - timedelta(days=random.randint(1, 365)),
            "updated_at": datetime.utcnow(),
            "last_login": datetime.utcnow() - timedelta(days=random.randint(0, 30)) if random.random() > 0.2 else None
        }
        users_to_create.append(customer)
    
    # Generate 20 drivers
    print("Generating 20 sample drivers...")
    for i in range(20):
        first_name = random.choice(FIRST_NAMES)
        last_name = random.choice(LAST_NAMES)
        phone_number = f"+91{random.randint(7000000000, 9999999999)}"
        
        driver = {
            "name": f"{first_name} {last_name}",
            "phone": phone_number,
            "email": f"{first_name.lower()}.{last_name.lower()}.driver{i}@example.com" if random.random() > 0.4 else None,
            "role": "driver",
            "password_hash": get_password_hash(phone_number[-6:]),
            "is_active": random.choice([True, True, True, False]),  # 75% active
            "is_verified": random.choice([True, True, False]),  # 66% verified
            "is_online": random.choice([True, False]) if random.random() > 0.3 else False,
            "total_rides": random.randint(0, 200),
            "rating": round(random.uniform(3.8, 5.0), 1),
            "total_earnings": round(random.uniform(5000, 150000), 2),
            "created_at": datetime.utcnow() - timedelta(days=random.randint(1, 365)),
            "updated_at": datetime.utcnow(),
            "last_login": datetime.utcnow() - timedelta(days=random.randint(0, 7)) if random.random() > 0.1 else None,
            "driving_license": f"DL{random.randint(1000000, 9999999)}" if random.random() > 0.2 else None
        }
        users_to_create.append(driver)
    
    # Insert all users
    print(f"Inserting {len(users_to_create)} users into database...")
    result = await db.users.insert_many(users_to_create)
    
    print(f"✓ Successfully created {len(result.inserted_ids)} users!")
    print(f"  - Customers: 30")
    print(f"  - Drivers: 20")
    print("\nDefault password for all users is the last 6 digits of their phone number.")
    
    # Show some sample phone numbers for testing
    print("\nSample customer phone numbers for testing:")
    customer_samples = [u for u in users_to_create if u["role"] == "customer"][:5]
    for user in customer_samples:
        print(f"  - {user['name']}: {user['phone']} (password: {user['phone'][-6:]})")
    
    client.close()

if __name__ == "__main__":
    print("=" * 60)
    print("POPULATING SAMPLE USER DATA")
    print("=" * 60)
    asyncio.run(populate_users())
    print("\n" + "=" * 60)
    print("DONE! User Management page should now show data.")
    print("=" * 60)
