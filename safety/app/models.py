"""
Pydantic models for Safety API
"""
from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
from enum import Enum


class SeverityLevel(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


class RashReportRequest(BaseModel):
    driver_id: str = Field(..., description="Unique driver identifier")
    ride_id: str = Field(..., description="Associated ride ID")
    speed_data: List[float] = Field(..., description="Array of speed readings in km/h")
    timestamps: List[str] = Field(..., description="Array of timestamps for each speed reading")


class PhoneUsageRequest(BaseModel):
    driver_id: str = Field(..., description="Unique driver identifier")
    ride_id: str = Field(..., description="Associated ride ID")
    detection_timestamps: List[str] = Field(..., description="Array of timestamps when phone usage was detected")


class AIIncidentSummary(BaseModel):
    """AI-generated incident summary"""
    summary: str = Field(..., description="Human-readable incident summary")
    severity: str = Field(..., description="AI-assessed severity")
    recommended_action: str = Field(..., description="Recommended admin action")
    risk_factors: List[str] = Field(default_factory=list, description="Identified risk factors")


class SafetyIncidentResponse(BaseModel):
    incident_detected: bool = Field(..., description="Whether unsafe behavior was detected")
    severity: SeverityLevel = Field(..., description="Severity level of the incident")
    driver_warned: bool = Field(..., description="Whether driver received a warning")
    escalated: bool = Field(..., description="Whether incident was escalated to admin")
    details: dict = Field(default_factory=dict, description="Additional incident details")
    ai_summary: Optional[AIIncidentSummary] = Field(None, description="AI-powered incident analysis")
    timestamp: datetime = Field(default_factory=datetime.utcnow)


class SpeedData(BaseModel):
    """Represents speed data point"""
    timestamp: float
    speed_kmh: float


class VisionAnalysisResult(BaseModel):
    """Computer vision analysis result"""
    phone_detected: bool
    confidence: float
    timestamp: float
