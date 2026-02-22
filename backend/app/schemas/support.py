from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime

class SupportTicketCreate(BaseModel):
    subject: str = Field(..., min_length=5, max_length=200)
    description: str = Field(..., min_length=10)
    category: str = Field(..., pattern="^(ride_issue|payment|driver_complaint|app_issue|lost_item|other)$")
    priority: str = Field("medium", pattern="^(low|medium|high)$")

class SupportTicketResolve(BaseModel):
    action_taken: str = Field(..., min_length=5)
    investigation_notes: str = Field(..., min_length=5)

class SupportTicketUpdate(BaseModel):
    status: Optional[str] = Field(None, pattern="^(open|in_progress|resolved)$")
    priority: Optional[str] = Field(None, pattern="^(low|medium|high)$")
