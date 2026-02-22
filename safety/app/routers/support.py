"""
AI Support API Endpoints
RAG-powered customer support for safety incidents
"""
from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel, Field
from typing import Optional
from ..services.support_copilot import get_support_copilot
from ..services.knowledge_base import get_knowledge_base

router = APIRouter(prefix="/support", tags=["AI Support"])


class SupportChatRequest(BaseModel):
    """Support chat request model"""
    message: str = Field(..., min_length=1, max_length=1000, description="Customer message")
    incident_id: Optional[str] = Field(None, description="Related incident/case ID")
    driver_id: Optional[str] = Field(None, description="Driver ID for context")


class SupportChatResponse(BaseModel):
    """Support chat response model"""
    reply: str = Field(..., description="AI-generated response")
    category: str = Field(..., description="Message category classification")
    escalate: bool = Field(..., description="Whether to escalate to human agent")
    reasoning: Optional[str] = Field(None, description="Reasoning for classification/escalation")


@router.post("/chat", response_model=SupportChatResponse)
def support_chat(request: SupportChatRequest):
    """
    AI Support Chatbot with RAG
    
    Provides grounded responses based on safety policies and incident data.
    Uses Azure OpenAI embeddings for semantic search and LLM for response generation.
    
    Categories:
    - refund_request: Customer asking for money back
    - safety_complaint: Reporting dangerous driving
    - driver_behavior: General driver conduct issues
    - escalation_inquiry: Request for manager/supervisor
    - policy_question: Questions about rules/procedures
    - general_inquiry: Other questions
    
    Escalation triggers:
    - Customer mentions "manager", "legal", "lawsuit"
    - Describes serious injury or accident
    - Policy doesn't cover the situation
    - Repeated issues with same driver
    """
    try:
        copilot = get_support_copilot()
        
        response = copilot.handle_query(
            message=request.message,
            incident_id=request.incident_id,
            driver_id=request.driver_id
        )
        
        return SupportChatResponse(**response)
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error processing support request: {str(e)}"
        )


@router.get("/knowledge-base/stats")
async def get_kb_stats():
    """
    Get knowledge base statistics
    
    Returns information about loaded documents and embeddings
    """
    kb = get_knowledge_base()
    stats = kb.get_stats()
    
    return {
        "knowledge_base": stats,
        "status": "operational" if stats["status"] == "ready" else "limited"
    }


@router.get("/categories")
async def get_support_categories():
    """
    Get list of supported message categories
    
    Returns all possible categories the AI can classify messages into
    """
    copilot = get_support_copilot()
    
    return {
        "categories": copilot.CATEGORIES,
        "descriptions": {
            "refund_request": "Customer requesting money back for incident",
            "safety_complaint": "Reporting rash driving or safety violations",
            "driver_behavior": "General driver conduct or professionalism issues",
            "escalation_inquiry": "Request for manager or supervisor involvement",
            "policy_question": "Questions about safety policies and procedures",
            "general_inquiry": "Other support questions"
        }
    }
