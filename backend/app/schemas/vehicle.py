from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
from enum import Enum

class VehicleType(str, Enum):
    SEDAN = "sedan"
    SUV = "suv"
    HATCHBACK = "hatchback"
    AUTO = "auto"
    BIKE = "bike"

class DocumentStatus(str, Enum):
    PENDING = "pending"
    VERIFIED = "verified"
    REJECTED = "rejected"
    EXPIRED = "expired"

class Document(BaseModel):
    type: str  # license, rc, insurance, puc, permit
    number: str
    status: DocumentStatus = DocumentStatus.PENDING
    expiry_date: Optional[datetime] = None
    verified_at: Optional[datetime] = None
    rejection_reason: Optional[str] = None

class VehicleCreate(BaseModel):
    vehicle_type: VehicleType
    make: str
    model: str
    year: int = Field(..., ge=2000, le=2026)
    color: str
    registration_number: str
    seating_capacity: int = Field(..., ge=1, le=8)

class VehicleResponse(BaseModel):
    id: str
    driver_id: str
    vehicle_type: VehicleType
    make: str
    model: str
    year: int
    color: str
    registration_number: str
    seating_capacity: int
    is_verified: bool
    documents: Optional[dict] = {}
    created_at: datetime
    
    class Config:
        from_attributes = True

class DocumentUpload(BaseModel):
    document_type: str
    document_number: str
    expiry_date: Optional[datetime] = None
