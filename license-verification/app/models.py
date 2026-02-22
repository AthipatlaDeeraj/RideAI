"""
Pydantic models for OCR verification
"""
from pydantic import BaseModel, Field
from typing import Optional, Literal
from datetime import datetime


class OCRUploadRequest(BaseModel):
    """Request model for license upload"""
    driver_id: str = Field(..., description="Driver ID from signup")
    signup_name: str = Field(..., description="Name from driver signup")


class OCRValidationResult(BaseModel):
    """Result of OCR validation"""
    status: Literal["verified", "failed", "pending"] = Field(..., description="Verification status")
    reason: Optional[str] = Field(None, description="Failure reason if failed")
    ai_message: str = Field(..., description="LangChain-generated friendly message")
    extracted_text: Optional[str] = Field(None, description="Full OCR extracted text")
    confidence: Optional[float] = Field(None, description="OCR confidence score")
    verified_at: Optional[datetime] = Field(None, description="Timestamp of verification")


class OCRStatusResponse(BaseModel):
    """Response for OCR status check"""
    driver_id: str
    ocr_status: Literal["verified", "failed", "pending"]
    ocr_reason: Optional[str] = None
    ocr_ai_message: Optional[str] = None
    ocr_verified_at: Optional[datetime] = None
    ocr_extracted_text: Optional[str] = None
    ocr_confidence: Optional[float] = None


class DriverSchemaExtension(BaseModel):
    """
    Fields to ADD to existing driver schema in backend/app/schemas/auth.py
    
    Add these fields to your SignupDriverRequest and DriverResponse models:
    """
    ocr_status: Literal["pending", "verified", "failed"] = Field(default="pending")
    ocr_reason: Optional[str] = None
    ocr_ai_message: Optional[str] = None
    ocr_verified_at: Optional[datetime] = None
