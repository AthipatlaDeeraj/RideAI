import httpx
import os
from pathlib import Path
from dotenv import load_dotenv

# Load .env file - try multiple possible locations
# 1. Project root (two levels up from backend/app/services/)
# 2. Backend directory (one level up)
# 3. Current working directory
base_path = Path(__file__).resolve().parent.parent.parent.parent
env_paths = [
    base_path / ".env",  # Project root
    base_path.parent / ".env",  # One level up (if backend is in a subdirectory)
    Path.cwd() / ".env",  # Current working directory
    Path.cwd().parent / ".env",  # Parent of current working directory
]

for env_path in env_paths:
    if env_path.exists():
        load_dotenv(env_path)
        break
else:
    # Fallback: try loading from current directory
    load_dotenv()

OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY", "")
OPENROUTER_API_URL = "https://openrouter.ai/api/v1/chat/completions"
OPENROUTER_MODEL = os.getenv("OPENROUTER_MODEL", "openai/gpt-3.5-turbo")

async def call_llm(system_prompt: str, user_prompt: str, max_tokens: int = 120) -> str:
    if not OPENROUTER_API_KEY:
        raise ValueError("OPENROUTER_API_KEY is not set in environment variables. Please check your .env file.")
    
    headers = {
        "Authorization": f"Bearer {OPENROUTER_API_KEY}",
        "Content-Type": "application/json"
    }
    payload = {
        "model": OPENROUTER_MODEL,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ],
        "max_tokens": max_tokens,
        "temperature": 0.7
    }
    
    try:
        async with httpx.AsyncClient(timeout=30) as client:
            response = await client.post(OPENROUTER_API_URL, headers=headers, json=payload)
            response.raise_for_status()
            data = response.json()
            
            if "choices" not in data or len(data["choices"]) == 0:
                raise ValueError("No response from LLM API")
            
            return data["choices"][0]["message"]["content"].strip()
    except httpx.HTTPStatusError as e:
        error_msg = f"HTTP error {e.response.status_code}: {e.response.text}"
        raise Exception(f"LLM API error: {error_msg}")
    except httpx.RequestError as e:
        raise Exception(f"Network error connecting to LLM API: {str(e)}")
    except Exception as e:
        raise Exception(f"Unexpected error calling LLM: {str(e)}")
