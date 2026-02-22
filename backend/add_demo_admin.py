import asyncio
from motor.motor_asyncio import AsyncIOMotorClient
from bson import ObjectId
from datetime import datetime, timedelta
import bcrypt
import random

MONGO_URI = "mongodb://localhost:27017/"
DB_NAME = "ride_aggregator"  # Change if your DB name is different

def hash_password(plain):
    return bcrypt.hashpw(plain.encode(), bcrypt.gensalt()).decode()

async def main():
    client = AsyncIOMotorClient(MONGO_URI)
    db = client[DB_NAME]

    # 1️⃣ USERS & VEHICLES
    vehicles = []
    drivers = []
    customers = []
    now = datetime.utcnow()

    # Create demo vehicles
    for i in range(5):
        v = {
            "_id": ObjectId(),
            "registration_number": f"DL{i+1}AB{random.randint(1000,9999)}",
            "model": random.choice(["Maruti Swift", "Hyundai i20", "Honda City", "Toyota Etios"]),
            "vehicle_type": random.choice(["car", "sedan", "suv"]),
            "is_verified": True,
            "created_at": now - timedelta(days=random.randint(10, 100)),
        }
        vehicles.append(v)
    await db.vehicles.insert_many(vehicles)

    # Create demo drivers
    ocr_statuses = ["verified", "pending", "rejected"]
    for i in range(8):
        ocr_status = random.choice(ocr_statuses)
        v = vehicles[i % len(vehicles)]
        d = {
            "_id": ObjectId(),
            "name": f"Driver Demo{i+1}",
            "phone": f"+91{random.randint(6000000000, 6999999999)}",
            "role": "driver",
            "password_hash": hash_password("driver123"),
            "is_active": random.choice([True, False]),
            "is_verified": ocr_status == "verified",
            "ocr_status": ocr_status,
            "ocr_confidence": round(random.uniform(0.4, 0.99), 2),
            "driving_license": f"DL{random.randint(10000,99999)}",
            "is_online": random.choice([True, False]),
            "vehicle_id": v["_id"],
            "created_at": now - timedelta(days=random.randint(10, 100)),
            "updated_at": now,
        }
        drivers.append(d)

    # Create demo customers
    for i in range(10):
        c = {
            "_id": ObjectId(),
            "name": f"Customer Demo{i+1}",
            "phone": f"+91{random.randint(7000000000, 9999999999)}",
            "role": "customer",
            "password_hash": hash_password("customer123"),
            "is_active": random.choice([True, False]),
            "is_verified": random.choice([True, False]),
            "rating": round(random.uniform(3.5, 5.0), 1),
            "total_rides": random.randint(0, 50),
            "created_at": now - timedelta(days=random.randint(10, 100)),
            "updated_at": now,
        }
        customers.append(c)

    await db.users.insert_many(drivers + customers)

    # 2️⃣ SUPPORT TICKETS
    support_tickets = []
    categories = ["ride_issue", "payment", "driver_complaint", "app_issue", "lost_item"]
    statuses = ["open", "in-progress", "resolved"]
    for i in range(6):
        status = random.choice(statuses)
        user = random.choice(customers + drivers)
        ticket = {
            "_id": ObjectId(),
            "user_id": user["_id"],
            "user_type": user["role"],
            "category": random.choice(categories),
            "subject": f"Demo ticket {i+1}",
            "description": f"This is a demo support ticket {i+1}.",
            "status": status,
            "priority": random.choice(["high", "medium", "low"]),
            "created_at": now - timedelta(days=random.randint(1, 30)),
            "updated_at": now,
        }
        if status == "resolved":
            ticket["action_taken"] = "Demo action taken"
            ticket["resolved_at"] = now - timedelta(days=random.randint(0, 5))
            ticket["investigation_notes"] = "Demo investigation notes"
        support_tickets.append(ticket)
    await db.support_tickets.insert_many(support_tickets)

    # 3️⃣ SAFETY INCIDENTS
    safety_types = ["rash_driving", "phone_usage", "harassment", "accident"]
    severities = ["low", "medium", "high"]
    safety_incidents = []
    for i in range(5):
        driver = random.choice(drivers)
        incident = {
            "_id": ObjectId(),
            "driver_id": driver["_id"],
            "ride_id": ObjectId(),  # Use a valid ride_id if you have demo rides
            "incident_type": random.choice(safety_types),
            "severity": random.choice(severities),
            "escalated": random.choice([True, False]),
            "ai_summary": f"AI detected {random.choice(safety_types)} for driver {driver['name']}",
            "created_at": now - timedelta(days=random.randint(1, 30)),
            "updated_at": now,
        }
        safety_incidents.append(incident)
    await db.safety_incidents.insert_many(safety_incidents)

    print("Demo data inserted safely. No existing data was modified or deleted.")
    client.close()

if __name__ == "__main__":
    asyncio.run(main())