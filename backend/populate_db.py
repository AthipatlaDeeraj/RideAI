import asyncio
import sys
import random
import uuid
from pathlib import Path
from datetime import datetime, timedelta
from motor.motor_asyncio import AsyncIOMotorClient

# Add backend directory to path
sys.path.insert(0, str(Path(__file__).parent))

from app.config import settings
from app.utils.security import get_password_hash

# Constants
CITIES = ["Delhi", "Gurgaon", "Noida", "Ghaziabad", "Faridabad"]
LOCATIONS = [
    {"address": "Indira Gandhi International Airport, T3", "coords": [77.1000, 28.5562]},
    {"address": "Rajiv Chowk Metro Station, Connaught Place", "coords": [77.2183, 28.6328]},
    {"address": "Cyber City, Gurgaon", "coords": [77.0878, 28.4951]},
    {"address": "DLF Mall of India, Noida", "coords": [77.3210, 28.5672]},
    {"address": "Hauz Khas Village", "coords": [77.1945, 28.5520]},
    {"address": "India Gate, New Delhi", "coords": [77.2295, 28.6129]},
    {"address": "Red Fort, Old Delhi", "coords": [77.2410, 28.6562]},
    {"address": "Akshardham Temple", "coords": [77.2773, 28.6127]},
    {"address": "Select Citywalk Mall, Saket", "coords": [77.2197, 28.5284]},
    {"address": "Vasant Kunj, South Delhi", "coords": [77.1587, 28.5295]},
    {"address": "Dwarka Sector 21", "coords": [77.0500, 28.5500]},
    {"address": "Jasola Apollo Metro Station", "coords": [77.2840, 28.5410]},
    {"address": "Golf Course Road, Gurgaon", "coords": [77.1000, 28.4500]},
    {"address": "Sector 18, Noida", "coords": [77.3250, 28.5700]}
]
VEHICLE_TYPES = ["bike", "auto", "car", "sedan", "suv"]
RIDE_STATUSES = ["completed", "cancelled", "searching_driver", "driver_assigned", "in_progress"]
GENDERS = ["Male", "Female"]
ISSUE_SUBJECTS = ["Payment Issue", "Ride Cancellation", "Driver Behavior", "App Crash", "Lost Item", "Safety Concern"]

FIRST_NAMES = [
    "Amit", "Priya", "Raj", "Sneha", "Vikram", "Anjali", "Arjun", "Divya",
    "Karan", "Pooja", "Rahul", "Neha", "Sanjay", "Ritu", "Aditya", "Kavya",
    "Rohan", "Meera", "Varun", "Swati", "Nikhil", "Anita", "Manish", "Deepa"
]
LAST_NAMES = [
    "Sharma", "Patel", "Singh", "Kumar", "Reddy", "Nair", "Gupta", "Verma",
    "Iyer", "Chopra", "Malhotra", "Desai", "Joshi", "Rao", "Mehta", "Agarwal"
]

async def populate_all():
    # Connect
    client = AsyncIOMotorClient(settings.MONGODB_URL)
    db = client[settings.MONGODB_DB_NAME]
    print(f"Connected to MongoDB: {settings.MONGODB_DB_NAME}")

    # Clear collections
    await db.users.delete_many({"role": {"$ne": "admin"}})
    await db.rides.delete_many({})
    await db.vehicles.delete_many({})
    await db.support_tickets.delete_many({})
    await db.safety_incidents.delete_many({})

    # 1. Create Customers
    print("Seeding Users...")
    customers = []
    for i in range(30):
        fname, lname = random.choice(FIRST_NAMES), random.choice(LAST_NAMES)
        phone = f"+91{random.randint(7000000000, 9999999999)}"
        is_active = random.random() > 0.15 # 15% chance of being inactive
        customers.append({
            "name": f"{fname} {lname}",
            "phone": phone,
            "email": f"{fname.lower()}.{lname.lower()}{i}@example.com",
            "role": "customer",
            "password": get_password_hash(phone[-6:]),
            "is_active": is_active,
            "is_verified": True,
            "total_rides": random.randint(5, 50),
            "rating": round(random.uniform(4.0, 5.0), 1),
            "created_at": datetime.utcnow() - timedelta(days=random.randint(30, 200)),
            "last_login": datetime.utcnow() - timedelta(hours=random.randint(0, 72))
        })
    c_result = await db.users.insert_many(customers)
    customer_ids = c_result.inserted_ids

    # 2. Create Drivers
    print("Seeding Drivers...")
    drivers = []
    for i in range(20):
        fname, lname = random.choice(FIRST_NAMES), random.choice(LAST_NAMES)
        phone = f"+91{random.randint(6000000000, 6999999999)}"
        
        # Determine verification status
        rand = random.random()
        if rand < 0.6:
            is_verified = True
            rejection_reason = None
            ocr_status = "verified"
            ocr_confidence = round(random.uniform(0.85, 0.99), 2)
        elif rand < 0.8:
            is_verified = False
            rejection_reason = None # Pending
            ocr_status = "pending"
            ocr_confidence = None
        else:
            is_verified = False
            rejection_reason = "Incomplete documentation or invalid vehicle details" # Rejected
            ocr_status = "failed"
            ocr_confidence = round(random.uniform(0.4, 0.6), 2)
            
        drivers.append({
            "name": f"{fname} {lname}",
            "phone": phone,
            "role": "driver",
            "password": get_password_hash(phone[-6:]),
            "is_active": True,
            "is_verified": is_verified,
            "rejection_reason": rejection_reason,
            "ocr_status": ocr_status,
            "ocr_confidence": ocr_confidence,
            "status": random.choice(["online", "offline", "on_ride"]),
            "is_online": True, # For legacy fields
            "rating": round(random.uniform(3.5, 4.9), 1),
            "total_rides": random.randint(20, 300),
            "total_earnings": round(random.uniform(10000, 50000), 2),
            "current_location": {
                "type": "Point",
                "coordinates": [77.0 + random.uniform(0, 0.4), 28.4 + random.uniform(0, 0.4)]
            },
            "created_at": datetime.utcnow() - timedelta(days=random.randint(60, 300)),
            "driving_license": f"DL{random.randint(10000, 99999)}"
        })
    d_result = await db.users.insert_many(drivers)
    driver_ids = d_result.inserted_ids

    # 3. Create Vehicles
    print("Seeding Vehicles...")
    vehicles = []
    for d_id in driver_ids:
        vehicles.append({
            "driver_id": d_id,
            "vehicle_type": random.choice(VEHICLE_TYPES),
            "registration_number": f"MH{random.randint(10, 99)}AB{random.randint(1000, 9999)}",
            "model": "Generic Car",
            "is_verified": True,
            "created_at": datetime.utcnow()
        })
    v_result = await db.vehicles.insert_many(vehicles)
    vehicle_map = {str(v["driver_id"]): v["_id"] for v in vehicles}

    # Link one vehicle to each driver document for easier lookup
    for d_id in driver_ids:
        await db.users.update_one({"_id": d_id}, {"$set": {"vehicle_id": vehicle_map[str(d_id)]}})

    # 4. Create Rides
    print("Seeding Rides...")
    rides = []
    # Historical Rides (Completed/Cancelled)
    for _ in range(100):
        c_id = random.choice(customer_ids)
        d_id = random.choice(driver_ids)
        status = random.choice(["completed", "completed", "completed", "cancelled"])
        created_at = datetime.utcnow() - timedelta(days=random.randint(0, 30), hours=random.randint(0, 23))
        fare = round(random.uniform(100, 800), 2)
        
        pickup = random.choice(LOCATIONS)
        dropoff = random.choice(LOCATIONS)
        while dropoff == pickup:
            dropoff = random.choice(LOCATIONS)
            
        rides.append({
            "customer_id": c_id,
            "driver_id": d_id if status == "completed" else None,
            "status": status,
            "pickup_location": {"address": pickup["address"], "coordinates": pickup["coords"]},
            "dropoff_location": {"address": dropoff["address"], "coordinates": dropoff["coords"]},
            "fare": fare,
            "distance_km": round(fare / 15, 1),
            "ride_type": random.choice(VEHICLE_TYPES),
            "created_at": created_at,
            "completed_at": created_at + timedelta(minutes=random.randint(15, 60)) if status == "completed" else None
        })
    
    # Active Rides for Live Monitor
    active_statuses = ["searching_driver", "driver_assigned", "in_progress"]
    for status in active_statuses:
        for _ in range(3):
            c_id = random.choice(customer_ids)
            d_id = random.choice(driver_ids) if status != "searching_driver" else None
            fare = round(random.uniform(150, 900), 2)
            
            pickup = random.choice(LOCATIONS)
            dropoff = random.choice(LOCATIONS)
            while dropoff == pickup:
                dropoff = random.choice(LOCATIONS)
                
            rides.append({
                "customer_id": c_id,
                "driver_id": d_id,
                "status": status,
                "pickup_location": {"address": pickup["address"], "coordinates": pickup["coords"]},
                "dropoff_location": {"address": dropoff["address"], "coordinates": dropoff["coords"]},
                "fare": fare,
                "distance_km": round(fare / 15, 1),
                "ride_type": random.choice(VEHICLE_TYPES),
                "created_at": datetime.utcnow() - timedelta(minutes=random.randint(2, 20))
            })
    
    # Clear existing rides before inserting new ones to avoid old hardcoded data
    await db.rides.delete_many({})
    await db.rides.insert_many(rides)

    # 5. Support Tickets
    print("Seeding Support Tickets...")
    
    # Get admin user
    admin_user = await db.users.find_one({"role": "admin"})
    admin_id = admin_user["_id"] if admin_user else None
    
    tickets = []
    categories = ["ride_issue", "payment", "driver_complaint", "app_issue", "lost_item", "other"]
    subjects_map = {
        "ride_issue": ["Driver canceled my ride", "Ride took wrong route", "Overcharged for ride"],
        "payment": ["Payment failed but money deducted", "Refund not received", "Wrong fare charged"],
        "driver_complaint": ["Driver was rude", "Driver asked to cancel", "Unsafe driving"],
        "app_issue": ["App crash during ride booking", "Unable to track driver", "Map not loading"],
        "lost_item": ["Left phone in car", "Forgot wallet", "Lost bag"],
        "other": ["Account issue", "Promo code not working", "Need ride receipt"]
    }
    
    for i in range(20):
        customer_idx = random.choice(range(len(customers)))
        customer_data = customers[customer_idx]
        customer_id = customer_ids[customer_idx]
        
        category = random.choice(categories)
        status_choice = random.choice(["open", "open", "in_progress", "resolved"])  # More open tickets
        created_time = datetime.utcnow() - timedelta(days=random.randint(0, 7))
        
        ticket = {
            "customer_id": customer_id,
            "customer_name": customer_data["name"],
            "customer_phone": customer_data["phone"],
            "subject": random.choice(subjects_map[category]),
            "description": f"I am facing an issue with {category.replace('_', ' ')}. Please help resolve this urgently.",
            "category": category,
            "priority": random.choice(["low", "medium", "medium", "high"]),  # More medium priority
            "status": status_choice,
            "created_at": created_time,
            "updated_at": created_time
        }
        
        # Add resolution details for resolved tickets
        if status_choice == "resolved" and admin_id:
            ticket["action_taken"] = f"Investigated the {category.replace('_', ' ')} and resolved the issue by contacting relevant parties."
            ticket["investigation_notes"] = f"Customer reported {category.replace('_', ' ')} on {created_time.strftime('%Y-%m-%d')}. Verified the details and processed refund/resolution."
            ticket["resolved_by"] = admin_id
            ticket["resolved_at"] = created_time + timedelta(hours=random.randint(2, 48))
            ticket["updated_at"] = ticket["resolved_at"]
        
        tickets.append(ticket)
    
    await db.support_tickets.delete_many({})
    await db.support_tickets.insert_many(tickets)

    # 6. Safety Incidents
    print("Seeding Safety Incidents...")
    incidents = []
    for _ in range(8):
        incidents.append({
            "incident_type": random.choice(["Rash Driving", "SOS Pressed", "Route Deviation"]),
            "severity": random.choice(["low", "medium", "high", "critical"]),
            "status": random.choice(["reported", "investigating", "resolved"]),
            "description": "Emergency alert triggered during ride.",
            "location": "Main Highway, Sector 45",
            "created_at": datetime.utcnow() - timedelta(days=random.randint(0, 3)),
            "updated_at": datetime.utcnow()
        })
    await db.safety_incidents.insert_many(incidents)

    print("\n" + "="*40)
    print("DATABASE SEEDING COMPLETE")
    print(f"Created {len(customer_ids)} Customers")
    print(f"Created {len(driver_ids)} Drivers")
    print(f"Created {len(rides)} Rides")
    print(f"Created {len(tickets)} Support Tickets")
    print(f"Created {len(incidents)} Safety Incidents")
    print("="*40)

    client.close()

if __name__ == "__main__":
    asyncio.run(populate_all())
