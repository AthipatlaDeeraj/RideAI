from pydantic import BaseModel, EmailStr, Field
from typing import Optional
from datetime import datetime

class UserBase(BaseModel):
    phone: str = Field(..., pattern=r'^\+?\d{10,15}$')
    name: str = Field(..., min_length=2, max_length=100)

class CustomerSignup(UserBase):
    password: str = Field(..., min_length=6)

class DriverSignupData(BaseModel):
    """Driver signup data (non-file fields)"""
    name: str = Field(..., min_length=2, max_length=100)
    phone: str = Field(..., pattern=r'^\+?\d{10,15}$')
    password: str = Field(..., min_length=6)
    driving_license: str = Field(..., min_length=5, max_length=50)
    vehicle_number: str = Field(..., min_length=5, max_length=20)
    vehicle_type: str = Field(..., pattern='^(sedan|suv|hatchback|auto|bike)$')

class UserLogin(BaseModel):
    phone: str = Field(..., pattern=r'^\+?\d{10,15}$')
    password: str

class UserResponse(BaseModel):
    id: str
    phone: str
    name: str
    role: str
    is_active: bool
    is_verified: bool
    created_at: datetime
    profile_picture: Optional[str] = None
    rating: Optional[float] = None
    total_rides: int = 0
    
    # Driver-specific fields
    driving_license: Optional[str] = None
    vehicle_id: Optional[str] = None
    
    # OCR License Verification Fields
    ocr_status: Optional[str] = "pending"  # pending, verified, failed
    ocr_reason: Optional[str] = None
    ocr_ai_message: Optional[str] = None
    ocr_verified_at: Optional[datetime] = None
    ocr_extracted_text: Optional[str] = None
    ocr_confidence: Optional[float] = None

    class Config:
        from_attributes = True

class UserUpdate(BaseModel):
    name: Optional[str] = None
    phone: Optional[str] = None
    profile_picture: Optional[str] = None

class Token(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    user: UserResponse

class TokenData(BaseModel):
    user_id: Optional[str] = None
    role: Optional[str] = None
