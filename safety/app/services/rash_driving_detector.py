"""
Rash Driving Detection Service
Analyzes speed patterns to detect unsafe driving behavior
"""
import statistics
from typing import List, Dict, Tuple, Any
from ..models import SeverityLevel


class RashDrivingDetector:
    """Detects rash driving based on speed analysis"""
    
    # Thresholds for detection
    SUDDEN_SPIKE_THRESHOLD = 20.0  # km/h change in 1 second
    HIGH_ACCELERATION_COUNT = 3     # Number of spikes to trigger warning
    ACCELERATION_VARIANCE_THRESHOLD = 150.0  # Variance threshold
    
    @staticmethod
    async def analyze_speed_data(speed_data: List[Dict[str, float]]) -> Dict[str, Any]:
        """
        Analyze speed data for rash driving patterns
        
        Args:
            speed_data: List of speed measurements with timestamps
            
        Returns:
            Analysis results with metrics and detection status
        """
        if len(speed_data) < 2:
            return {
                "rash_driving_detected": False,
                "severity": SeverityLevel.LOW,
                "metrics": {},
                "reason": "Insufficient data"
            }
        
        # Calculate accelerations (speed changes)
        accelerations = []
        sudden_spikes = 0
        
        for i in range(1, len(speed_data)):
            prev_speed = speed_data[i - 1]["speed_kmh"]
            current_speed = speed_data[i]["speed_kmh"]
            acceleration = abs(current_speed - prev_speed)
            
            accelerations.append(acceleration)
            
            # Count sudden spikes
            if acceleration > RashDrivingDetector.SUDDEN_SPIKE_THRESHOLD:
                sudden_spikes += 1
        
        # Calculate variance of accelerations
        if len(accelerations) > 1:
            acceleration_variance = statistics.variance(accelerations)
        else:
            acceleration_variance = 0
        
        # Calculate average speed
        avg_speed = statistics.mean([d["speed_kmh"] for d in speed_data])
        max_speed = max([d["speed_kmh"] for d in speed_data])
        
        # Determine severity
        severity, rash_detected = RashDrivingDetector._determine_severity(
            sudden_spikes, acceleration_variance, max_speed
        )
        
        metrics = {
            "sudden_spikes_count": sudden_spikes,
            "acceleration_variance": round(acceleration_variance, 2),
            "average_speed_kmh": round(avg_speed, 2),
            "max_speed_kmh": round(max_speed, 2),
            "data_points": len(speed_data)
        }
        
        return {
            "rash_driving_detected": rash_detected,
            "severity": severity,
            "metrics": metrics,
            "reason": RashDrivingDetector._get_detection_reason(
                sudden_spikes, acceleration_variance, max_speed
            )
        }
    
    @staticmethod
    def _determine_severity(
        sudden_spikes: int,
        acceleration_variance: float,
        max_speed: float
    ) -> Tuple[SeverityLevel, bool]:
        """
        Determine severity level based on metrics
        
        Returns:
            Tuple of (severity_level, is_rash_driving)
        """
        # High severity conditions (easier to trigger for testing)
        if (sudden_spikes >= 4 or
            acceleration_variance > 200 or
            max_speed > 100):
            return SeverityLevel.HIGH, True
        
        # Medium severity conditions (easier to trigger)
        if (sudden_spikes >= 2 or
            acceleration_variance > 100 or
            max_speed > 80):
            return SeverityLevel.MEDIUM, True
        
        # Low severity - any spike or fast driving detected
        if sudden_spikes >= 1 or max_speed > 60:
            return SeverityLevel.LOW, True  # Now counts as violation!
        
        # No violation detected
        return SeverityLevel.LOW, False
    
    @staticmethod
    def _get_detection_reason(
        sudden_spikes: int,
        acceleration_variance: float,
        max_speed: float
    ) -> str:
        """Generate human-readable reason for detection"""
        reasons = []
        
        if sudden_spikes >= RashDrivingDetector.HIGH_ACCELERATION_COUNT:
            reasons.append(f"Excessive sudden speed changes ({sudden_spikes} spikes detected)")
        
        if acceleration_variance > RashDrivingDetector.ACCELERATION_VARIANCE_THRESHOLD:
            reasons.append(f"High acceleration variance ({acceleration_variance:.1f})")
        
        if max_speed > 100:
            reasons.append(f"Excessive speed detected ({max_speed:.1f} km/h)")
        
        if not reasons:
            reasons.append("Normal driving behavior")
        
        return "; ".join(reasons)
