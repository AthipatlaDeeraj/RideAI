from datetime import datetime
import math
from app.config import settings
from app.schemas.ride import Location

class PricingService:
    @staticmethod
    def calculate_distance(pickup: Location, dropoff: Location) -> float:
        """Calculate distance between two coordinates using Haversine formula"""
        lat1, lon1 = math.radians(pickup.latitude), math.radians(pickup.longitude)
        lat2, lon2 = math.radians(dropoff.latitude), math.radians(dropoff.longitude)
        
        dlat = lat2 - lat1
        dlon = lon2 - lon1
        
        a = math.sin(dlat/2)**2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon/2)**2
        c = 2 * math.asin(math.sqrt(a))
        
        # Earth radius in kilometers
        radius = 6371
        distance = radius * c
        
        return round(distance, 2)
    
    @staticmethod
    def estimate_duration(distance_km: float) -> int:
        """Estimate ride duration in minutes (assuming average speed 30 km/h)"""
        return max(int((distance_km / 30) * 60), 5)
    
    @staticmethod
    def get_surge_multiplier() -> float:
        """Get surge pricing multiplier based on time"""
        current_hour = datetime.now().hour
        
        # Peak hours: 8-10 AM, 5-8 PM
        if (8 <= current_hour < 10) or (17 <= current_hour < 20):
            return settings.PEAK_HOUR_MULTIPLIER
        
        # Night hours: 11 PM - 6 AM
        if current_hour >= 23 or current_hour < 6:
            return settings.NIGHT_HOUR_MULTIPLIER
        
        return 1.0
    
    @staticmethod
    def calculate_fare(distance_km: float, duration_minutes: int, ride_type: str = "economy") -> dict:
        """Calculate total fare for a ride"""
        # Base fare
        base_fare = settings.BASE_FARE
        
        # Distance and time fare
        distance_fare = distance_km * settings.PER_KM_RATE
        time_fare = duration_minutes * settings.PER_MINUTE_RATE
        
        # Ride type multiplier
        type_multipliers = {
            "economy": 1.0,
            "premium": 1.5,
            "shared": 0.7,
            "luxury": 2.0
        }
        type_multiplier = type_multipliers.get(ride_type, 1.0)
        
        # Surge multiplier
        surge_multiplier = PricingService.get_surge_multiplier()
        
        # Calculate total
        subtotal = (base_fare + distance_fare + time_fare) * type_multiplier
        total_fare = subtotal * surge_multiplier
        
        # Apply minimum fare
        total_fare = max(total_fare, settings.MINIMUM_FARE)
        
        return {
            "base_fare": round(base_fare, 2),
            "distance_fare": round(distance_fare, 2),
            "time_fare": round(time_fare, 2),
            "surge_multiplier": surge_multiplier,
            "total_fare": round(total_fare, 2)
        }
    
    @staticmethod
    def calculate_driver_earnings(total_fare: float) -> dict:
        """Calculate driver earnings after commission"""
        commission = total_fare * settings.PLATFORM_COMMISSION
        driver_earnings = total_fare - commission
        
        return {
            "total_fare": round(total_fare, 2),
            "platform_commission": round(commission, 2),
            "driver_earnings": round(driver_earnings, 2)
        }
