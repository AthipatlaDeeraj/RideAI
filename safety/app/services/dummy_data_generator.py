"""
Dummy Data Generator for Driver Safety Monitoring
Simulates speed data and vision analysis results
"""
import random
from typing import List, Dict, Any
from datetime import datetime, timedelta


class DummyDataGenerator:
    """Generates realistic dummy data for testing safety features"""
    
    @staticmethod
    def generate_speed_profile(
        duration_seconds: int = 300,
        base_speed: float = 50.0,
        is_rash: bool = False
    ) -> List[Dict[str, float]]:
        """
        Generate speed data over time
        
        Args:
            duration_seconds: Duration of the ride in seconds
            base_speed: Average speed in km/h
            is_rash: Whether to simulate rash driving behavior
            
        Returns:
            List of speed data points with timestamp and speed
        """
        speed_data = []
        current_time = datetime.utcnow()
        
        for i in range(duration_seconds):
            timestamp = (current_time + timedelta(seconds=i)).timestamp()
            
            if is_rash:
                # Simulate rash driving with frequent sudden spikes
                if i % 10 == 0:  # Sudden acceleration every 10 seconds
                    speed = base_speed + random.uniform(25, 45)  # Big spike
                elif i % 7 == 0:  # Sudden braking
                    speed = max(0, base_speed - random.uniform(15, 30))
                else:
                    speed = base_speed + random.uniform(-10, 25)
            else:
                # Normal driving but with occasional violations for testing
                if i % 30 == 0:  # Occasional spike
                    speed = base_speed + random.uniform(15, 30)
                else:
                    speed = base_speed + random.uniform(-5, 10)
            
            speed_data.append({
                "timestamp": timestamp,
                "speed_kmh": max(0, speed)  # Speed can't be negative
            })
        
        return speed_data
    
    @staticmethod
    def generate_vision_analysis(
        duration_seconds: int = 60,
        phone_usage_probability: float = 0.0
    ) -> list[Dict[str, Any]]:
        """
        Generate computer vision analysis results
        
        Args:
            duration_seconds: Duration of monitoring
            phone_usage_probability: Probability of phone detection (0.0 to 1.0)
            
        Returns:
            List of vision analysis results
        """
        results = []
        current_time = datetime.utcnow()
        
        # Sample every 2 seconds (realistic for CV processing)
        for i in range(0, duration_seconds, 2):
            timestamp = (current_time + timedelta(seconds=i)).timestamp()
            phone_detected = random.random() < phone_usage_probability
            
            results.append({
                "timestamp": timestamp,
                "phone_detected": phone_detected,
                "confidence": random.uniform(0.85, 0.99) if phone_detected else random.uniform(0.1, 0.3)
            })
        
        return results
    
    @staticmethod
    def get_driver_history(driver_id: str) -> Dict[str, Any]:
        """
        Get simulated driver safety history
        
        Args:
            driver_id: Driver identifier
            
        Returns:
            Dictionary with driver's safety record
        """
        # Simulate different driver profiles
        driver_hash = hash(driver_id) % 3
        
        if driver_hash == 0:  # Good driver
            return {
                "total_warnings": random.randint(0, 2),
                "total_incidents": random.randint(0, 1),
                "last_incident_days_ago": random.randint(30, 180),
                "safety_score": random.uniform(85, 100)
            }
        elif driver_hash == 1:  # Average driver
            return {
                "total_warnings": random.randint(2, 5),
                "total_incidents": random.randint(1, 3),
                "last_incident_days_ago": random.randint(7, 30),
                "safety_score": random.uniform(60, 85)
            }
        else:  # Risky driver
            return {
                "total_warnings": random.randint(5, 15),
                "total_incidents": random.randint(3, 8),
                "last_incident_days_ago": random.randint(1, 7),
                "safety_score": random.uniform(30, 60)
            }
