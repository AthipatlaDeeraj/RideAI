"""
FastAPI Main Application
AI Chatbot with RAG capabilities using LangChain and FAISS
"""
from fastapi import FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import List, Dict, Optional, Any
from contextlib import asynccontextmanager
import logging
from datetime import datetime
import uuid

from app.config import settings
from app.rag import get_rag_system
from app.llm import get_chat_llm

# Configure logging
logging.basicConfig(
    level=logging.INFO if settings.DEBUG else logging.WARNING,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


# Pydantic models for request/response
class ChatMessage(BaseModel):
    """Chat message model"""
    message: str = Field(..., min_length=1, max_length=2000, description="User's message")
    session_id: Optional[str] = Field(None, description="Session ID for conversation tracking")


class ChatResponse(BaseModel):
    """Chat response model"""
    reply: str = Field(..., description="AI generated answer")
    session_id: str = Field(..., description="Session ID for this conversation")
    timestamp: datetime = Field(default_factory=datetime.utcnow)


class HealthResponse(BaseModel):
    """Health check response"""
    status: str
    app_name: str
    version: str
    vector_store: Dict[str, Any]
    llm: Dict[str, Any]


class ConversationHistory:
    """In-memory conversation history manager"""
    
    def __init__(self):
        self.conversations: Dict[str, List[Dict[str, str]]] = {}
        self.max_sessions = 100  # Limit number of stored sessions
    
    def add_message(self, session_id: str, role: str, content: str):
        """Add a message to conversation history"""
        if session_id not in self.conversations:
            self.conversations[session_id] = []
        
        self.conversations[session_id].append({
            "role": role,
            "content": content,
            "timestamp": datetime.utcnow().isoformat()
        })
        
        # Cleanup old sessions if exceeding limit
        if len(self.conversations) > self.max_sessions:
            oldest_session = min(self.conversations.keys())
            del self.conversations[oldest_session]
    
    def get_history(self, session_id: str) -> List[Dict[str, str]]:
        """Get conversation history for a session"""
        return self.conversations.get(session_id, [])
    
    def clear_session(self, session_id: str):
        """Clear conversation history for a session"""
        if session_id in self.conversations:
            del self.conversations[session_id]
    
    def get_stats(self) -> Dict[str, Any]:
        """Get statistics about stored conversations"""
        return {
            "active_sessions": len(self.conversations),
            "total_messages": sum(len(msgs) for msgs in self.conversations.values())
        }


# Global conversation history
conversation_history = ConversationHistory()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application startup and shutdown events"""
    # Startup
    logger.info("Starting AI Chatbot Backend...")
    logger.info(f"Debug mode: {settings.DEBUG}")
    
    # Initialize LangSmith tracing if configured
    if settings.LANGCHAIN_TRACING_V2 and settings.LANGCHAIN_API_KEY:
        import os
        os.environ["LANGCHAIN_TRACING_V2"] = "true"
        os.environ["LANGCHAIN_API_KEY"] = settings.LANGCHAIN_API_KEY
        os.environ["LANGCHAIN_PROJECT"] = settings.LANGCHAIN_PROJECT
        logger.info("LangSmith tracing enabled")
    
    # Initialize RAG system
    try:
        rag_system = get_rag_system()
        await rag_system.initialize_from_directory()
        logger.info("✅ RAG system initialized successfully")
    except Exception as e:
        logger.error(f"❌ Failed to initialize RAG system: {str(e)}")
        raise
    
    # Initialize LLM
    try:
        chat_llm = get_chat_llm()
        logger.info("✅ Chat LLM initialized successfully")
    except Exception as e:
        logger.error(f"❌ Failed to initialize Chat LLM: {str(e)}")
        raise
    
    logger.info("🚀 Application started successfully")
    
    yield
    
    # Shutdown
    logger.info("Shutting down AI Chatbot Backend...")
    logger.info("👋 Application shutdown complete")


# Create FastAPI app
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="AI-powered chatbot with RAG capabilities using LangChain, OpenAI, and FAISS",
    lifespan=lifespan,
    docs_url="/docs" if settings.DEBUG else None,
    redoc_url="/redoc" if settings.DEBUG else None
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["*"],
    expose_headers=["*"],
    max_age=600,
)


@app.get("/", response_model=HealthResponse)
async def root():
    """Health check endpoint"""
    rag_system = get_rag_system()
    chat_llm = get_chat_llm()
    
    return HealthResponse(
        status="healthy",
        app_name=settings.APP_NAME,
        version=settings.APP_VERSION,
        vector_store=rag_system.get_store_stats(),
        llm=chat_llm.get_model_info()
    )


@app.get("/health")
async def health_check():
    """Simple health check"""
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat(),
        "conversations": conversation_history.get_stats()
    }



@app.get("/chat")
async def chat_info():
    """
    Information about the chat endpoint
    Use POST method to send messages
    """
    return {
        "message": "Chat endpoint is ready. Use POST method to send messages.",
        "usage": {
            "method": "POST",
            "url": "/chat",
            "body": {
                "message": "Your question here",
                "session_id": "optional-session-id"
            }
        },
        "example": {
            "curl": 'curl -X POST http://localhost:8002/chat -H "Content-Type: application/json" -d \'{"message": "How do I book a ride?"}\''
        }
    }


@app.post("/chat", response_model=ChatResponse)
async def chat(message: ChatMessage):
    """
    Main chat endpoint
    
    Accepts user message and returns AI-generated response using RAG
    """
    try:
        # Generate or use existing session ID
        session_id = message.session_id or str(uuid.uuid4())
        
        logger.info(f"Processing chat request - Session: {session_id}, Message: {message.message[:50]}...")
        
        # Get systems
        rag_system = get_rag_system()
        chat_llm = get_chat_llm()
        
        # Retrieve relevant context from vector store
        logger.info("Retrieving context from vector store...")
        context = await rag_system.retrieve_context(message.message)
        
        # Get conversation history
        history = conversation_history.get_history(session_id)
        
        # Generate response using LLM
        logger.info("Generating response with LLM...")
        reply = await chat_llm.generate_response(
            question=message.message,
            context=context,
            chat_history=history
        )
        
        # Save to conversation history
        conversation_history.add_message(session_id, "user", message.message)
        conversation_history.add_message(session_id, "assistant", reply)
        
        logger.info(f"✅ Successfully generated response for session: {session_id}")
        
        return ChatResponse(
            reply=reply,
            session_id=session_id,
            timestamp=datetime.utcnow()
        )
        
    except ValueError as e:
        logger.error(f"Validation error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Error processing chat request: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="An error occurred while processing your request. Please try again."
        )


@app.post("/chat/clear/{session_id}")
async def clear_conversation(session_id: str):
    """Clear conversation history for a session"""
    try:
        conversation_history.clear_session(session_id)
        logger.info(f"Cleared conversation history for session: {session_id}")
        return {
            "status": "success",
            "message": f"Conversation history cleared for session {session_id}"
        }
    except Exception as e:
        logger.error(f"Error clearing conversation: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to clear conversation history"
        )


@app.get("/chat/history/{session_id}")
async def get_conversation_history(session_id: str):
    """Get conversation history for a session"""
    try:
        history = conversation_history.get_history(session_id)
        return {
            "session_id": session_id,
            "messages": history,
            "message_count": len(history)
        }
    except Exception as e:
        logger.error(f"Error getting conversation history: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve conversation history"
        )


@app.get("/stats")
async def get_stats():
    """Get application statistics"""
    try:
        rag_system = get_rag_system()
        return {
            "app": {
                "name": settings.APP_NAME,
                "version": settings.APP_VERSION,
                "debug": settings.DEBUG
            },
            "conversations": conversation_history.get_stats(),
            "vector_store": rag_system.get_store_stats(),
            "llm": get_chat_llm().get_model_info()
        }
    except Exception as e:
        logger.error(f"Error getting stats: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve statistics"
        )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8001,
        reload=settings.DEBUG,
        log_level="info" if settings.DEBUG else "warning"
    )
