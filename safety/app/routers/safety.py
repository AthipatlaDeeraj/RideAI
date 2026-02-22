"""
Safety API Endpoints
Handles driver safety monitoring, rash driving detection, and phone usage detection
Enhanced with AI-powered incident analysis using LangChain
"""
from fastapi import APIRouter, HTTPException, status
from ..models import (
    RashReportRequest,
    PhoneUsageRequest,
    SafetyIncidentResponse,
    SeverityLevel,
    AIIncidentSummary
)
from ..services import RashDrivingDetector, EscalationService, DummyDataGenerator, ai_analyzer

router = APIRouter(prefix="/safety", tags=["Safety Monitoring"])


@router.post("/rash-report", response_model=SafetyIncidentResponse)
async def report_rash_driving(request: RashReportRequest):
    """
    Analyze rash driving based on speed data
    
    Flow:
    1. Receive speed data and timestamps
    2. Convert to expected format
    3. Analyze speed data for rash driving patterns
    4. Process violations and escalate if needed
    5. Generate AI summary
    6. Return results with escalation status
    
    Returns:
        SafetyIncidentResponse with detection results and escalation status
    """
    try:
        # Step 1: Get driver history
        driver_history = DummyDataGenerator.get_driver_history(request.driver_id)
        
        # Step 2: Convert speed_data array to expected format
        speed_data_formatted = [
            {"speed_kmh": speed, "timestamp": timestamp}
            for speed, timestamp in zip(request.speed_data, request.timestamps)
        ]
        
        # Step 3: Analyze provided speed data for rash driving
        analysis_result = await RashDrivingDetector.analyze_speed_data(speed_data_formatted)
        
        # Step 4: Generate AI-powered incident summary (before escalation)
        ai_summary = await ai_analyzer.analyze_rash_driving_incident(
            complaint_text=f"Rash driving detected with {len(request.speed_data)} speed readings",
            analysis_result=analysis_result,
            driver_history=driver_history,
            driver_warned=False,  # Will be determined by escalation
            escalated=False
        )
        
        # Step 5: Process incident through escalation service with data
        incident_data = {
            "ride_id": request.ride_id,
            "metrics": analysis_result["metrics"],
            "ai_summary": ai_summary.dict()
        }
        driver_warned, escalated = await EscalationService.process_incident(
            driver_id=request.driver_id,
            severity=analysis_result["severity"],
            incident_type="rash_driving",
            incident_data=incident_data
        )
        
        # Step 6: Build response
        details = {
            "ride_id": request.ride_id,
            "speed_data_points": len(request.speed_data),
            "timestamps_provided": len(request.timestamps),
            "analysis": analysis_result["metrics"],
            "detection_reason": analysis_result["reason"],
            "driver_history": driver_history,
            "current_warnings": EscalationService.driver_warnings.get(request.driver_id, 0)
        }
        
        return SafetyIncidentResponse(
            incident_detected=analysis_result["rash_driving_detected"],
            severity=analysis_result["severity"],
            driver_warned=driver_warned,
            escalated=escalated,
            details=details,
            ai_summary=AIIncidentSummary(**ai_summary.dict())
        )
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error processing rash driving report: {str(e)}"
        )


@router.post("/phone-usage", response_model=SafetyIncidentResponse)
async def detect_phone_usage(request: PhoneUsageRequest):
    """
    Detect phone usage while driving based on detection timestamps
    
    Flow:
    1. Receive phone detection timestamps
    2. Analyze detection frequency
    3. Determine severity based on frequency
    4. Warn/escalate as needed
    
    Returns:
        SafetyIncidentResponse with phone usage detection results
    """
    try:
        # Step 1: Get driver history
        driver_history = DummyDataGenerator.get_driver_history(request.driver_id)
        
        # Step 2: Analyze detection timestamps
        phone_detections = len(request.detection_timestamps)
        
        # Determine severity based on number of detections
        incident_detected = phone_detections > 0
        
        if phone_detections >= 5:  # 5 or more detections - HIGH
            severity = SeverityLevel.HIGH
        elif phone_detections >= 3:  # 3-4 detections - MEDIUM
            severity = SeverityLevel.MEDIUM
        elif phone_detections > 0:  # 1-2 detections - LOW
            severity = SeverityLevel.LOW
        else:
            severity = SeverityLevel.LOW
            incident_detected = False

        # Step 2.5: Generate AI-powered incident summary (before escalation)
        detection_details = {
            "phone_detections": phone_detections,
            "detection_timestamps": request.detection_timestamps,
            "severity": severity.value
        }
        
        ai_summary = await ai_analyzer.analyze_phone_usage_incident(
            detection_details=detection_details,
            driver_history=driver_history,
            driver_warned=False,  # Will be determined by escalation
            escalated=False
        )
        
        # Step 3: Process through escalation with data
        incident_data = {
            "ride_id": request.ride_id,
            "phone_detections": phone_detections,
            "ai_summary": ai_summary.dict()
        }
        driver_warned, escalated = await EscalationService.process_incident(
            driver_id=request.driver_id,
            severity=severity,
            incident_type="phone_usage",
            incident_data=incident_data
        )
        
        # Step 4: Build response
        details = {
            "ride_id": request.ride_id,
            "phone_detections": phone_detections,
            "detection_timestamps": request.detection_timestamps,
            "driver_history": driver_history,
            "current_warnings": EscalationService.driver_warnings.get(request.driver_id, 0)
        }
        
        return SafetyIncidentResponse(
            incident_detected=incident_detected,
            severity=severity,
            driver_warned=driver_warned,
            escalated=escalated,
            details=details,
            ai_summary=AIIncidentSummary(**ai_summary.dict())
        )
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error detecting phone usage: {str(e)}"
        )


@router.get("/driver/{driver_id}/status")
async def get_driver_safety_status(driver_id: str):
    """
    Get current safety status for a driver
    
    Returns warning count, escalation count, and risk level
    """
    status_info = EscalationService.get_driver_status(driver_id)
    driver_history = DummyDataGenerator.get_driver_history(driver_id)
    
    return {
        "driver_id": driver_id,
        "total_warnings": status_info["warnings"],  # Rename for clarity
        "escalation_count": status_info["escalations"],
        "status": "escalated" if status_info["escalations"] > 0 else "warned" if status_info["warnings"] > 0 else "active",
        "safety_score": driver_history["safety_score"],
        "total_incidents_history": driver_history["total_incidents"],
        "recent_incidents": status_info["recent_incidents"]
    }


@router.post("/driver/{driver_id}/reset")
async def reset_driver_warnings(driver_id: str):
    """
    Reset warnings for a driver (admin action)
    
    Useful for testing or after driver training completion
    """
    if driver_id in EscalationService.driver_warnings:
        old_warnings = EscalationService.driver_warnings[driver_id]
        old_escalations = EscalationService.driver_escalations.get(driver_id, 0)
        EscalationService.driver_warnings[driver_id] = 0
        EscalationService.driver_escalations[driver_id] = 0
        # Also clear recent incidents for clean testing
        if driver_id in EscalationService.driver_recent_incidents:
            EscalationService.driver_recent_incidents[driver_id] = []
        return {
            "message": f"Driver {driver_id} warnings reset",
            "previous_warnings": old_warnings,
            "previous_escalations": old_escalations
        }
    return {
        "message": f"No warnings found for driver {driver_id}",
        "previous_warnings": 0,
        "previous_escalations": 0
    }
