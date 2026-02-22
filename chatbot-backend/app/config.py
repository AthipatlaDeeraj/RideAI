"""
Configuration module for chatbot backend
Handles environment variables and application settings
"""
from pydantic_settings import BaseSettings, SettingsConfigDict
from functools import lru_cache
from typing import Optional
import os


class Settings(BaseSettings):
    """Application settings loaded from environment variables"""
    
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore"
    )
    
    # API Configuration
    APP_NAME: str = "AI Chatbot Backend"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = True
    
    # Google Gemini Configuration
    GOOGLE_API_KEY: str = ""
    GEMINI_MODEL: str = "gemini-flash-latest"
    GEMINI_EMBEDDING_MODEL: str = "models/embedding-001"
    
    # Model Configuration
    MODEL_TEMPERATURE: float = 0.7
    MODEL_MAX_TOKENS: int = 500
    
    # Embedding Configuration
    EMBEDDING_CHUNK_SIZE: int = 1000
    EMBEDDING_CHUNK_OVERLAP: int = 200
    
    # LangSmith Configuration (Optional)
    LANGCHAIN_TRACING_V2: bool = False
    LANGCHAIN_API_KEY: Optional[str] = None
    LANGCHAIN_PROJECT: str = "chatbot-rag"
    LANGCHAIN_ENDPOINT: str = "https://api.smith.langchain.com"
    
    # Vector Store Configuration
    FAISS_INDEX_PATH: str = "faiss_index"
    TOP_K_DOCUMENTS: int = 3
    
    # Memory Configuration
    MAX_CONVERSATION_HISTORY: int = 10
    
    # Data Paths
    DATA_DIR: str = "data"
    FAQ_FILE: str = "faq.txt"
    POLICIES_FILE: str = "policies.txt"
    
    # CORS Configuration
    CORS_ORIGINS: list = [
        "http://localhost:3000",
        "http://localhost:5173",
        "http://localhost:5174",
        "http://localhost:8080",
    ]


@lru_cache()
def get_settings() -> Settings:
    """
    Get cached settings instance
    Using lru_cache ensures settings are loaded only once
    """
    return Settings()


# Get settings instance
settings = get_settings()
