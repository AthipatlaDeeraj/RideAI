"""
Configuration settings for OCR verification service
"""
import os
from dotenv import load_dotenv

load_dotenv()

# OpenRouter Settings
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY", "")
OPENROUTER_MODEL = os.getenv("OPENROUTER_MODEL", "google/gemini-2.0-flash-001")
OPENROUTER_BASE_URL = "https://openrouter.ai/api/v1"

print(f"[CONFIG] OpenRouter Key Configured: {bool(OPENROUTER_API_KEY)}")

# LangSmith Tracing
LANGCHAIN_TRACING_V2 = os.getenv("LANGCHAIN_TRACING_V2", "true")
LANGCHAIN_API_KEY = os.getenv("LANGCHAIN_API_KEY", "")
LANGCHAIN_PROJECT = os.getenv("LANGCHAIN_PROJECT", "ride-ocr-demo")

# Service Settings
SERVICE_PORT = int(os.getenv("SERVICE_PORT", "8003"))
UPLOAD_DIR = "uploads/licenses"

# MongoDB Settings
MONGODB_URI = os.getenv("MONGODB_URI", "mongodb://localhost:27017")
MONGODB_DB_NAME = os.getenv("MONGODB_DB_NAME", "ride_aggregator")

# Create upload directory
os.makedirs(UPLOAD_DIR, exist_ok=True)

# Validation Settings
MIN_NAME_SIMILARITY = 0.6  # 60% similarity threshold
VALID_LICENSE_PATTERNS = ["DL", "LICENSE", "LIC"]  # Common patterns in license numbers
