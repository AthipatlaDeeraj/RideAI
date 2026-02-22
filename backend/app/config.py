from pydantic_settings import BaseSettings
from typing import Optional
import os
from dotenv import load_dotenv

load_dotenv()

class Settings(BaseSettings):
    # Application
    APP_NAME: str = os.getenv("APP_NAME", "Ride Aggregator API")
    APP_VERSION: str = os.getenv("APP_VERSION", "1.0.0")
    DEBUG: bool = os.getenv("DEBUG", "True") == "True"
    ENVIRONMENT: str = os.getenv("ENVIRONMENT", "development")
    
    # Server
    HOST: str = os.getenv("HOST", "0.0.0.0")
    PORT: int = int(os.getenv("PORT", 8000))
    
    # MongoDB
    MONGODB_URL: str = os.getenv("MONGODB_URL", "mongodb://localhost:27017")
    MONGODB_DB_NAME: str = os.getenv("MONGODB_DB_NAME", "ride_aggregator")
    
    # JWT
    SECRET_KEY: str = os.getenv("SECRET_KEY", "your-secret-key-change-in-production-min-32-chars")
    ALGORITHM: str = os.getenv("ALGORITHM", "HS256")
    ACCESS_TOKEN_EXPIRE_MINUTES: int = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", 30))
    REFRESH_TOKEN_EXPIRE_DAYS: int = int(os.getenv("REFRESH_TOKEN_EXPIRE_DAYS", 7))
    
    # CORS
    FRONTEND_URL: str = os.getenv("FRONTEND_URL", "http://localhost:5174")
    
    # Pricing
    BASE_FARE: float = float(os.getenv("BASE_FARE", 50))
    PER_KM_RATE: float = float(os.getenv("PER_KM_RATE", 12))
    PER_MINUTE_RATE: float = float(os.getenv("PER_MINUTE_RATE", 2))
    PLATFORM_COMMISSION: float = float(os.getenv("PLATFORM_COMMISSION", 0.20))
    CANCELLATION_FEE: float = float(os.getenv("CANCELLATION_FEE", 30))
    MINIMUM_FARE: float = float(os.getenv("MINIMUM_FARE", 40))
    
    # Surge Pricing
    PEAK_HOUR_MULTIPLIER: float = float(os.getenv("PEAK_HOUR_MULTIPLIER", 1.5))
    NIGHT_HOUR_MULTIPLIER: float = float(os.getenv("NIGHT_HOUR_MULTIPLIER", 1.3))
    
    # Payment Gateway
    PAYMENT_GATEWAY_KEY: str = os.getenv("PAYMENT_GATEWAY_KEY", "")
    PAYMENT_GATEWAY_SECRET: str = os.getenv("PAYMENT_GATEWAY_SECRET", "")
    
    # SMS Gateway
    SMS_API_KEY: str = os.getenv("SMS_API_KEY", "")
    SMS_SENDER_ID: str = os.getenv("SMS_SENDER_ID", "RIDEPRO")
    
    # Google Maps
    GOOGLE_MAPS_API_KEY: str = os.getenv("GOOGLE_MAPS_API_KEY", "")
    
    # Admin
    ADMIN_EMAIL: str = os.getenv("ADMIN_EMAIL", "admin@rideflow.com")
    ADMIN_PASSWORD: str = os.getenv("ADMIN_PASSWORD", "Admin@123")
    
    class Config:
        case_sensitive = True

settings = Settings()
