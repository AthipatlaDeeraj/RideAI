from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File, Form
from motor.motor_asyncio import AsyncIOMotorDatabase
from app.database import get_database
from app.schemas.auth import CustomerSignup, UserLogin, Token, UserResponse
from app.utils.security import get_password_hash, verify_password, create_access_token, create_refresh_token
from app.middleware.auth import get_current_user
from datetime import datetime
from bson import ObjectId
from pymongo.errors import DuplicateKeyError
import os
import shutil
from pathlib import Path
import httpx
from typing import Optional

router = APIRouter(prefix="/auth", tags=["Authentication"])

# Create uploads directory
UPLOAD_DIR = Path("uploads/profile_photos")
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

# OCR service configuration
OCR_SERVICE_URL = os.getenv("OCR_SERVICE_URL", "http://localhost:8003")

async def check_ocr_service_status(driver_id: str) -> Optional[dict]:
    """
    Check driver's OCR verification status from the OCR service
    Returns None if service is unavailable
    """
    try:
        async with httpx.AsyncClient(timeout=5.0) as client:
            response = await client.get(f"{OCR_SERVICE_URL}/driver/ocr-status/{driver_id}")
            if response.status_code == 200:
                return response.json()
            return None
    except Exception as e:
        print(f"[OCR Service Check] Failed to connect: {e}")
        return None

def serialize_user(user: dict) -> dict:
    """Convert MongoDB user document to response format"""
    return {
        "id": str(user["_id"]),
        "phone": user["phone"],
        "name": user["name"],
        "role": user["role"],
        "is_active": user.get("is_active", True),
        "is_verified": user.get("is_verified", False),
        "created_at": user.get("created_at", datetime.utcnow()),
        "profile_picture": user.get("profile_picture"),
        "rating": user.get("rating"),
        "total_rides": user.get("total_rides", 0),
        "driving_license": user.get("driving_license"),
        "vehicle_id": str(user["vehicle_id"]) if user.get("vehicle_id") else None,
        # OCR fields
        "ocr_status": user.get("ocr_status", "pending"),
        "ocr_reason": user.get("ocr_reason"),
        "ocr_ai_message": user.get("ocr_ai_message"),
        "ocr_verified_at": user.get("ocr_verified_at"),
        "ocr_extracted_text": user.get("ocr_extracted_text"),
        "ocr_confidence": user.get("ocr_confidence")
    }

@router.post("/signup/customer", response_model=Token, status_code=status.HTTP_201_CREATED)
async def signup_customer(user_data: CustomerSignup, db: "AsyncIOMotorDatabase" = Depends(get_database)):  # type: ignore
    """Register a new customer with name, phone, and password"""
    
    # Check if phone already exists
    existing_phone = await db.users.find_one({"phone": user_data.phone})
    if existing_phone:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Phone number already registered"
        )
    
    # Create customer document
    user_doc = {
        "phone": user_data.phone,
        "name": user_data.name,
        "role": "customer",
        "password_hash": get_password_hash(user_data.password),
        "is_active": True,
        "is_verified": True,  # Customers are auto-verified
        "created_at": datetime.utcnow(),
        "updated_at": datetime.utcnow(),
        "total_rides": 0,
        "rating": None
    }
    
    result = await db.users.insert_one(user_doc)
    user_doc["_id"] = result.inserted_id
    
    # Create tokens
    access_token = create_access_token({"sub": str(result.inserted_id), "role": "customer"})
    refresh_token = create_refresh_token({"sub": str(result.inserted_id), "role": "customer"})
    
    return {
        "access_token": access_token,
        "refresh_token": refresh_token,
        "token_type": "bearer",
        "user": serialize_user(user_doc)
    }

@router.post("/signup/driver", response_model=Token, status_code=status.HTTP_201_CREATED)
async def signup_driver(
    name: str = Form(..., min_length=2, max_length=100),
    phone: str = Form(..., pattern=r'^\+?[1-9]\d{9,14}$'),
    password: str = Form(..., min_length=6),
    driving_license: str = Form(..., min_length=5, max_length=50),
    vehicle_number: str = Form(..., min_length=5, max_length=20),
    vehicle_type: str = Form(..., pattern='^(sedan|suv|hatchback|auto|bike)$'),
    profile_photo: UploadFile = File(...),
    db: "AsyncIOMotorDatabase" = Depends(get_database)  # type: ignore
):
    """
    Register a new driver with:
    - name, phone, password
    - driving_license, vehicle_number, vehicle_type
    - profile_photo (file upload)
    
    Driver status will be "pending verification" until admin approves.
    """
    
    # Validate phone format
    import re
    if not re.match(r'^\+?[1-9]\d{9,14}$', phone):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid phone number format"
        )
    
    # Check if phone already exists
    existing_phone = await db.users.find_one({"phone": phone})
    if existing_phone:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Phone number already registered"
        )
    
    # Check if vehicle registration number already exists
    existing_vehicle = await db.vehicles.find_one({"registration_number": vehicle_number})
    if existing_vehicle:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Vehicle registration number already registered"
        )
    
    # Validate profile photo
    allowed_extensions = {'.jpg', '.jpeg', '.png', '.webp'}
    filename = profile_photo.filename or "photo.jpg"
    file_ext = os.path.splitext(filename)[1].lower()
    if file_ext not in allowed_extensions:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid file type. Allowed: {', '.join(allowed_extensions)}"
        )
    
    # Save profile photo
    file_name = f"{phone}_{datetime.utcnow().timestamp()}{file_ext}"
    file_path = UPLOAD_DIR / file_name
    
    try:
        with file_path.open("wb") as buffer:
            shutil.copyfileobj(profile_photo.file, buffer)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to save profile photo: {str(e)}"
        )
    
    # Create driver user document
    user_doc = {
        "phone": phone,
        "name": name,
        "role": "driver",
        "password_hash": get_password_hash(password),
        "driving_license": driving_license,
        "is_active": True,
        "is_verified": True,  # Auto-approved for easier testing
        "is_online": False,
        "profile_picture": str(file_path),
        "created_at": datetime.utcnow(),
        "updated_at": datetime.utcnow(),
        "total_rides": 0,
        "rating": None,
        # Initialize OCR fields
        "ocr_status": "pending",
        "ocr_reason": None,
        "ocr_ai_message": None,
        "ocr_verified_at": None,
        "ocr_extracted_text": None,
        "ocr_confidence": None
    }
    try:
        # Create driver user document
        result = await db.users.insert_one(user_doc)
        driver_id = result.inserted_id
        user_doc["_id"] = driver_id
        
        # Create vehicle document
        vehicle_doc = {
            "driver_id": driver_id,
            "vehicle_type": vehicle_type,
            "registration_number": vehicle_number,
            "is_verified": True,  # Auto-approved for easier testing
            "created_at": datetime.utcnow(),
            "documents": {}
        }
        
        try:
            vehicle_result = await db.vehicles.insert_one(vehicle_doc)
            user_doc["vehicle_id"] = vehicle_result.inserted_id
            
            # Update user with vehicle_id
            await db.users.update_one(
                {"_id": driver_id},
                {"$set": {"vehicle_id": vehicle_result.inserted_id}}
            )
        except DuplicateKeyError:
            # Clean up user if vehicle creation fails
            await db.users.delete_one({"_id": driver_id})
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Vehicle registration number already registered"
            )
        except Exception as e:
            # Clean up user if vehicle creation fails
            await db.users.delete_one({"_id": driver_id})
            # Remove uploaded file
            try:
                file_path.unlink()
            except:
                pass
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to create vehicle record: {str(e)}"
            )
            
    except DuplicateKeyError:
        # Remove uploaded file
        try:
            file_path.unlink()
        except:
            pass
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Phone number already registered"
        )
    except Exception as e:
        # Remove uploaded file
        try:
            file_path.unlink()
        except:
            pass
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create user account: {str(e)}"
        )
    
    # Create tokens
    access_token = create_access_token({"sub": str(driver_id), "role": "driver"})
    refresh_token = create_refresh_token({"sub": str(driver_id), "role": "driver"})
    
    return {
        "access_token": access_token,
        "refresh_token": refresh_token,
        "token_type": "bearer",
        "user": serialize_user(user_doc)
    }

@router.post("/login", response_model=Token)
async def login(credentials: UserLogin, db: "AsyncIOMotorDatabase" = Depends(get_database)):  # type: ignore
    """Login with phone and password"""
    
    # Find user by phone
    user = await db.users.find_one({"phone": credentials.phone})
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid phone number or password"
        )
    
    # Verify password
    if not verify_password(credentials.password, user["password_hash"]):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid phone number or password"
        )
    
    # Check if user is active
    if not user.get("is_active", True):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Account is deactivated"
        )
    
    # Check OCR verification for drivers
    if user["role"] == "driver":
        ocr_status = user.get("ocr_status", "pending")
        if ocr_status != "verified":
            ocr_message = user.get("ocr_ai_message", "Please upload your driving license for verification")
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"License verification required. {ocr_message}. Upload at: http://localhost:8003/driver/upload-license with driver_id={str(user['_id'])} and signup_name={user['name']}"
            )
    
    # Create tokens
    access_token = create_access_token({"sub": str(user["_id"]), "role": user["role"]})
    refresh_token = create_refresh_token({"sub": str(user["_id"]), "role": user["role"]})
    
    # Update last login
    await db.users.update_one(
        {"_id": user["_id"]},
        {"$set": {"last_login": datetime.utcnow()}}
    )
    
    return {
        "access_token": access_token,
        "refresh_token": refresh_token,
        "token_type": "bearer",
        "user": serialize_user(user)
    }

@router.get("/me", response_model=UserResponse)
async def get_current_user_info(
    current_user: dict = Depends(get_current_user),
    db: "AsyncIOMotorDatabase" = Depends(get_database)  # type: ignore
):
    """Get current authenticated user information"""
    return serialize_user(current_user)

@router.get("/verification-status")
async def check_verification_status(
    current_user: dict = Depends(get_current_user)
):
    """
    Check if driver is verified by admin.
    Drivers must be verified before accepting rides.
    """
    if current_user["role"] != "driver":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="This endpoint is only for drivers"
        )
    
    return {
        "is_verified": current_user.get("is_verified", False),
        "message": "Verified - You can accept rides" if current_user.get("is_verified") else "Pending verification - Admin approval required"
    }

@router.get("/ocr-upload-info/{driver_id}")
async def get_ocr_upload_info(
    driver_id: str,
    db: "AsyncIOMotorDatabase" = Depends(get_database)  # type: ignore
):
    """
    Get OCR upload instructions for a newly signed-up driver
    """
    # Verify driver exists
    try:
        driver = await db.users.find_one({"_id": ObjectId(driver_id), "role": "driver"})
        if not driver:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Driver not found"
            )
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid driver ID"
        )
    
    return {
        "driver_id": driver_id,
        "driver_name": driver["name"],
        "ocr_status": driver.get("ocr_status", "pending"),
        "upload_url": f"{OCR_SERVICE_URL}/driver/upload-license",
        "instructions": "Please upload a clear photo of your driving license. Make sure the license number, name, and expiry date are clearly visible.",
        "required_params": {
            "driver_id": driver_id,
            "signup_name": driver["name"]
        }
    }
@router.post("/sync-ocr-status/{driver_id}")
async def sync_ocr_status(
    driver_id: str,
    db: "AsyncIOMotorDatabase" = Depends(get_database)  # type: ignore
):
    """
    Sync driver's OCR verification status from the OCR service to the main database
    This should be called after a driver uploads their license
    """
    # Verify driver exists
    try:
        driver = await db.users.find_one({"_id": ObjectId(driver_id), "role": "driver"})
        if not driver:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Driver not found"
            )
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid driver ID"
        )
    
    # Get OCR status from OCR service
    ocr_data = await check_ocr_service_status(driver_id)
    
    if not ocr_data:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="OCR service is currently unavailable"
        )
    
    # Update driver document with OCR data
    # OCR service returns fields with 'ocr_' prefix
    update_data = {
        "ocr_status": ocr_data.get("ocr_status", "pending"),
        "ocr_reason": ocr_data.get("ocr_reason"),
        "ocr_ai_message": ocr_data.get("ocr_ai_message"),
        "ocr_verified_at": datetime.fromisoformat(ocr_data["ocr_verified_at"]) if ocr_data.get("ocr_verified_at") else None,
        "ocr_extracted_text": ocr_data.get("ocr_extracted_text"),
        "ocr_confidence": ocr_data.get("ocr_confidence"),
        "updated_at": datetime.utcnow()
    }
    
    await db.users.update_one(
        {"_id": ObjectId(driver_id)},
        {"$set": update_data}
    )
    
    # Get updated driver
    updated_driver = await db.users.find_one({"_id": ObjectId(driver_id)})
    
    return {
        "message": "OCR status synced successfully",
        "driver": serialize_user(updated_driver)
    }