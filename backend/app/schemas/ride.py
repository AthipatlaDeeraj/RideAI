from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
from enum import Enum

class RideStatus(str, Enum):
    SEARCHING_DRIVER = "searching_driver"
    DRIVER_ASSIGNED = "driver_assigned"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    PAID = "paid"
    CANCELLED = "cancelled"

class RideType(str, Enum):
    ECONOMY = "economy"
    PREMIUM = "premium"
    SHARED = "shared"
    LUXURY = "luxury"

class Location(BaseModel):
    address: str
    latitude: float = Field(..., ge=-90, le=90)
    longitude: float = Field(..., ge=-180, le=180)
    coordinates: List[float]  # [longitude, latitude] for MongoDB GeoJSON

class RideRequest(BaseModel):
    pickup_location: Location
    dropoff_location: Location
    ride_type: RideType = RideType.ECONOMY
    scheduled_time: Optional[datetime] = None
    passenger_count: int = Field(1, ge=1, le=6)
    notes: Optional[str] = None

class RideEstimate(BaseModel):
    distance_km: float
    duration_minutes: int
    base_fare: float
    distance_fare: float
    time_fare: float
    surge_multiplier: float
    total_fare: float
    estimated_arrival_time: int  # minutes

class RideResponse(BaseModel):
    id: str
    customer_id: str
    driver_id: Optional[str] = None
    pickup_location: Location
    dropoff_location: Location
    ride_type: RideType
    status: RideStatus
    distance_km: Optional[float] = None
    duration_minutes: Optional[int] = None
    fare: Optional[float] = None
    otp: Optional[str] = None
    driver_info: Optional[dict] = None
    vehicle_info: Optional[dict] = None
    created_at: datetime
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True

class RideUpdate(BaseModel):
    status: Optional[RideStatus] = None
    driver_id: Optional[str] = None
    otp: Optional[str] = None

class RideCancel(BaseModel):
    reason: str
    cancelled_by: str  # customer or driver

class RideRating(BaseModel):
    ride_id: str
    rating: int = Field(..., ge=1, le=5)
    feedback: Optional[str] = None

class PaymentMethod(str, Enum):
    WALLET = "wallet"
    QR_CODE = "qr_code"
    CARD = "card"
    CASH = "cash"

class PaymentRequest(BaseModel):
    ride_id: str
    payment_method: PaymentMethod
    amount: float

class DriverLocationUpdate(BaseModel):
    latitude: float = Field(..., ge=-90, le=90)
    longitude: float = Field(..., ge=-180, le=180)
    heading: Optional[float] = Field(None, ge=0, le=360)

class RideRequestNotification(BaseModel):
    ride_id: str
    pickup_location: Location
    dropoff_location: Location
    estimated_fare: float
    distance_km: float
    customer_name: str
