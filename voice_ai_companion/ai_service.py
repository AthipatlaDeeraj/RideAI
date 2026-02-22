import os
import json
from typing import Any, Dict

from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY")

client = OpenAI(
    api_key=GROQ_API_KEY,
    base_url="https://api.groq.com/openai/v1",
)


SYSTEM_PROMPT = """
You are a strict ride booking information extractor.

Extract the following fields from the user input:
- source (starting location)
- destination (ending location)
- ride_type (bike, cab, auto)

Rules:
- Extract only explicitly mentioned information.
- Do NOT assume or infer missing values.
- If a field is not mentioned, return null.
- ride_type must be exactly one of: "bike", "cab", "auto" or null.
- Do not include explanations.
- Return ONLY valid JSON.

Format:
{
  "source": string | null,
  "destination": string | null,
  "ride_type": string | null
}
"""


def extract_ride_details(user_input: str) -> Dict[str, Any]:
    """Call Groq LLaMA 3.1 to extract ride details.

    Always returns either the parsed JSON object or an error payload.
    """
    if not GROQ_API_KEY:
        return {"error": "Server is not configured: missing GROQ_API_KEY"}

    response = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        temperature=0,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_input},
        ],
    )

    content = response.choices[0].message.content if response.choices else None
    if not content:
        return {"error": "Empty response"}

    try:
        data = json.loads(content)
    except Exception:
        return {"error": "Invalid JSON", "raw": content}

    # Enforce schema strictly
    result: Dict[str, Any] = {
        "source": data.get("source"),
        "destination": data.get("destination"),
        "ride_type": data.get("ride_type"),
    }

    allowed = {"bike", "cab", "auto"}
    rt = result.get("ride_type")
    if rt is None:
        result["ride_type"] = None
    else:
        rt_str = str(rt).strip().lower()
        result["ride_type"] = rt_str if rt_str in allowed else None

    for key in ("source", "destination"):
        val = result.get(key)
        if val is None:
            result[key] = None
        else:
            result[key] = str(val)

    return result
