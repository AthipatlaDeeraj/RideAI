"""
Escalation Service
Manages the escalation flow: complaint → analyze → warn → escalate
"""
from typing import Dict, Tuple, Any, Optional
from ..models import SeverityLevel
from .dummy_data_generator import DummyDataGenerator


class EscalationService:
    """Handles safety incident escalation logic"""
    
    # In-memory storage for warnings (in production, use a database)
    driver_warnings: Dict[str, int] = {}
    driver_escalations: Dict[str, int] = {}
    driver_recent_incidents: Dict[str, list] = {}  # Store recent incidents
    ride_warnings: Dict[str, int] = {}  # Track warnings per ride_id
    
    WARNING_THRESHOLD = 2  # Number of warnings before escalation
    
    @staticmethod
    async def process_incident(
        driver_id: str,
        severity: SeverityLevel,
        incident_type: str,
        incident_data: Optional[Dict[str, Any]] = None
    ) -> Tuple[bool, bool]:
        """
        Process safety incident and determine warning/escalation
        
        Args:
            driver_id: Driver identifier
            severity: Severity level of the incident
            incident_type: Type of incident (rash_driving, phone_usage, etc.)
            incident_data: Additional incident data to store
            
        Returns:
            Tuple of (driver_warned, escalated_to_admin)
        """
        # Get driver history
        driver_history = DummyDataGenerator.get_driver_history(driver_id)
        
        # Initialize warning count if not exists (start fresh at 0 for testing)
        if driver_id not in EscalationService.driver_warnings:
            EscalationService.driver_warnings[driver_id] = 0  # Start at 0 for clean testing
        
        if driver_id not in EscalationService.driver_escalations:
            EscalationService.driver_escalations[driver_id] = 0
            
        if driver_id not in EscalationService.driver_recent_incidents:
            EscalationService.driver_recent_incidents[driver_id] = []
        
        driver_warned = False
        escalated = False
        
        # Determine action based on severity
        if severity == SeverityLevel.HIGH:
            # High severity: immediate warning and possibly escalate
            driver_warned = True
            EscalationService.driver_warnings[driver_id] += 1
            
            # Check if should escalate
            if EscalationService.driver_warnings[driver_id] >= EscalationService.WARNING_THRESHOLD:
                escalated = True
                EscalationService.driver_escalations[driver_id] += 1
                await EscalationService._notify_admin(driver_id, incident_type, severity)
            else:
                await EscalationService._warn_driver(driver_id, incident_type, severity)
        
        elif severity == SeverityLevel.MEDIUM:
            # Medium severity: warn driver
            driver_warned = True
            EscalationService.driver_warnings[driver_id] += 1
            
            # Escalate if threshold reached (same as HIGH severity for consistency)
            if EscalationService.driver_warnings[driver_id] >= EscalationService.WARNING_THRESHOLD:
                escalated = True
                EscalationService.driver_escalations[driver_id] += 1
                await EscalationService._notify_admin(driver_id, incident_type, severity)
            else:
                await EscalationService._warn_driver(driver_id, incident_type, severity)
        
        else:  # LOW severity
            # Low severity: always warn for any detected incident
            driver_warned = True
            EscalationService.driver_warnings[driver_id] += 1
            await EscalationService._warn_driver(driver_id, incident_type, severity)
        
        # Store incident in recent incidents (keep last 10)
        from datetime import datetime
        incident_record = {
            "timestamp": datetime.utcnow().isoformat(),
            "type": incident_type,
            "severity": severity.value,
            "warned": driver_warned,
            "escalated": escalated,
            "data": incident_data or {}
        }
        EscalationService.driver_recent_incidents[driver_id].insert(0, incident_record)
        print(f"📝 Stored incident for driver {driver_id}: Type={incident_type}, Severity={severity.value}, Warned={driver_warned}")
        print(f"📊 Total incidents for driver {driver_id}: {len(EscalationService.driver_recent_incidents[driver_id])}")
        # Keep only last 10 incidents
        EscalationService.driver_recent_incidents[driver_id] = EscalationService.driver_recent_incidents[driver_id][:10]
        
        # Track warnings per ride if ride_id is available
        if incident_data and "ride_id" in incident_data:
            ride_id = incident_data["ride_id"]
            if ride_id not in EscalationService.ride_warnings:
                EscalationService.ride_warnings[ride_id] = 0
            if driver_warned:
                EscalationService.ride_warnings[ride_id] += 1
        
        return driver_warned, escalated
    
    @staticmethod
    async def _warn_driver(driver_id: str, incident_type: str, severity: SeverityLevel):
        """Send warning to driver (simulated)"""
        print(f"⚠️  WARNING sent to driver {driver_id}")
        print(f"   Incident: {incident_type} | Severity: {severity.value}")
        print(f"   Total warnings: {EscalationService.driver_warnings.get(driver_id, 0)}")
    
    @staticmethod
    async def _notify_admin(driver_id: str, incident_type: str, severity: SeverityLevel):
        """Escalate to admin (simulated)"""
        print(f"🚨 ESCALATED to Admin!")
        print(f"   Driver: {driver_id}")
        print(f"   Incident: {incident_type} | Severity: {severity.value}")
        print(f"   Total warnings: {EscalationService.driver_warnings.get(driver_id, 0)}")
        print(f"   Total escalations: {EscalationService.driver_escalations.get(driver_id, 0)}")
    
    @staticmethod
    def get_driver_status(driver_id: str) -> Dict[str, Any]:
        """Get current warning/escalation status for a driver"""
        return {
            "driver_id": driver_id,
            "warnings": EscalationService.driver_warnings.get(driver_id, 0),
            "escalations": EscalationService.driver_escalations.get(driver_id, 0),
            "at_risk": EscalationService.driver_warnings.get(driver_id, 0) >= EscalationService.WARNING_THRESHOLD,
            "recent_incidents": EscalationService.driver_recent_incidents.get(driver_id, [])
        }
    
    @staticmethod
    def get_ride_warning_count(ride_id: str) -> int:
        """Get warning count for a specific ride"""
        return EscalationService.ride_warnings.get(ride_id, 0)
