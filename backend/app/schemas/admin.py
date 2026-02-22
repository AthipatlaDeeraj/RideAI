from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime

# --- Shared Models ---

class AIResponse(BaseModel):
    answer: str
    confidence: Optional[float] = None
    sources: Optional[List[str]] = None

# --- Safety Models ---

class SafetyIncidentBase(BaseModel):
    type: str = Field(..., description="Type of incident (e.g., Accident, Harassment, SOS)")
    severity: str = Field(..., pattern="^(critical|high|medium|low)$")
    description: str
    location: Optional[str] = None
    ride_id: Optional[str] = None
    driver_id: Optional[str] = None
    customer_id: Optional[str] = None

class SafetyIncidentCreate(SafetyIncidentBase):
    pass

class SafetyIncidentUpdate(BaseModel):
    status: Optional[str] = Field(None, pattern="^(reported|investigating|resolved|closed)$")
    action_taken: Optional[str] = None
    notes: Optional[str] = None

class SafetyIncidentResponse(SafetyIncidentBase):
    id: str
    status: str
    created_at: datetime
    updated_at: datetime
    action_taken: Optional[str] = None
    notes: Optional[str] = None

    class Config:
        from_attributes = True

class IncidentCounts(BaseModel):
    total: int
    critical: int
    investigating: int
    resolved: int

class SafetyDashboardResponse(BaseModel):
    counts: IncidentCounts
    incidents: List[SafetyIncidentResponse]

# --- Support Models ---

class TicketMessage(BaseModel):
    sender: str
    sender_type: str = Field(..., pattern="^(user|admin|system)$")
    text: str
    time: str

class SupportTicketBase(BaseModel):
    subject: str
    description: str
    priority: str = Field("medium", pattern="^(high|medium|low)$")
    user_id: str
    user_type: str = Field(..., pattern="^(customer|driver)$")

class SupportTicketCreate(SupportTicketBase):
    pass

class SupportTicketUpdate(BaseModel):
    status: Optional[str] = Field(None, pattern="^(open|in-progress|resolved)$")
    priority: Optional[str] = Field(None, pattern="^(high|medium|low)$")

class SupportTicketReply(BaseModel):
    message: str

class SupportTicketResponse(SupportTicketBase):
    id: str
    status: str
    created_at: datetime
    updated_at: datetime
    messages: List[TicketMessage] = []
    user_name: Optional[str] = None  # Populated from user_id

    class Config:
        from_attributes = True

class TicketCounts(BaseModel):
    total: int
    open: int
    in_progress: int
    resolved: int

class SupportDashboardResponse(BaseModel):
    counts: TicketCounts
    tickets: List[SupportTicketResponse]

# --- Analytics Models ---

class KPI(BaseModel):
    total_revenue: float
    total_rides: int
    active_users: int
    avg_wait_time: float
    revenue_change: float
    rides_change: float

class RevenueTrendItem(BaseModel):
    date: str
    revenue: float
    rides: int

class HourlyData(BaseModel):
    hour: str
    rides: int

class RideTypeData(BaseModel):
    name: str
    value: float
    count: int
    color: str

class DriverPerformanceItem(BaseModel):
    name: str
    drivers: int
    color: str

class UserGrowthItem(BaseModel):
    month: str
    customers: int
    drivers: int

class SummaryStats(BaseModel):
    completion_rate: float
    avg_distance: float
    avg_fare: float

class AnalyticsOverviewResponse(BaseModel):
    kpi: KPI
    revenue_trend: List[RevenueTrendItem]
    hourly_data: List[HourlyData]
    ride_type_data: List[RideTypeData]
    driver_performance: List[DriverPerformanceItem]
    user_growth_data: List[UserGrowthItem]
    summary: SummaryStats

class AnalyticsSummaryResponse(BaseModel):
    summary: str

class AskAIRequest(BaseModel):
    question: str
    days: int = 7
