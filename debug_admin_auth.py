import asyncio
import os
import sys
from motor.motor_asyncio import AsyncIOMotorClient
from datetime import datetime, timedelta
from jose import jwt

# Add backend to path
sys.path.append(os.path.join(os.getcwd(), 'backend'))

# Mock settings
class Settings:
    SECRET_KEY = "your-secret-key-keep-it-secret"  # Default from config.py usually
    ALGORITHM = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES = 30

settings = Settings()

async def debug_auth():
    print("--- Debugging Admin Auth ---")
    
    # 1. Connect to DB
    client = AsyncIOMotorClient("mongodb://localhost:27017")
    db = client["ride_aggregator"]
    
    # 2. Find Admin User
    phone = "+919999999999"
    user = await db.users.find_one({"phone": phone})
    
    if not user:
        print(f"❌ User {phone} NOT FOUND in database!")
        return
        
    print(f"✅ User found: {user.get('name')}")
    print(f"   Role: {user.get('role')}")
    print(f"   ID: {user.get('_id')}")
    
    if user.get("role") != "admin":
        print(f"❌ ERROR: User role is '{user.get('role')}', expected 'admin'")
    else:
        print("✅ User role is correct.")

    # 3. Simulate Token Generation (from auth.py logic)
    token_data = {"sub": str(user["_id"]), "role": user["role"]}
    expire = datetime.utcnow() + timedelta(minutes=30)
    to_encode = token_data.copy()
    to_encode.update({"exp": expire, "type": "access"})
    
    # Needs to match backend config exactly
    # Let's try to import the actual config if possible
    try:
        from app.config import settings as real_settings
        print(f"   Using REAL settings: SECRET_KEY={real_settings.SECRET_KEY[:5]}...")
        secret = real_settings.SECRET_KEY
        algo = real_settings.ALGORITHM
    except ImportError:
        print("   Using MOCK settings (ensure this matches backend!)")
        secret = "your-secret-key-keep-it-secret"
        algo = "HS256"
        
    token = jwt.encode(to_encode, secret, algorithm=algo)
    print(f"✅ Generated Token: {token[:20]}...")
    
    # 4. Simulate Token Decoding (from middleware/auth.py logic)
    try:
        payload = jwt.decode(token, secret, algorithms=[algo])
        print(f"✅ Decoded Payload: {payload}")
        
        if payload.get("role") != "admin":
             print(f"❌ ERROR: Decoded payload role is '{payload.get('role')}'")
        else:
             print("✅ Decoded role is correct.")
             
    except Exception as e:
        print(f"❌ Token Decode Failed: {e}")

    client.close()

if __name__ == "__main__":
    asyncio.run(debug_auth())
