from fastapi import FastAPI, UploadFile, File, Request, HTTPException
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, Literal
import requests
import time
import os
from dotenv import load_dotenv

from ai_service import extract_ride_details

load_dotenv()

app = FastAPI()

# Enable CORS for frontend integration
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://localhost:5174",
        "http://localhost:3000",
        "http://127.0.0.1:5173",
        "*"
    ],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["*"],
)

templates = Jinja2Templates(directory="templates")

ASSEMBLYAI_API_KEY = os.getenv("ASSEMBLYAI_API_KEY")

headers = {
    "authorization": ASSEMBLYAI_API_KEY or "",
}


class ExtractRideRequest(BaseModel):
    text: str


class ExtractRideResponse(BaseModel):
    source: Optional[str]
    destination: Optional[str]
    ride_type: Optional[Literal["bike", "cab", "auto"]]


@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})


@app.post("/extract-ride", response_model=ExtractRideResponse)
async def extract_ride(payload: ExtractRideRequest):
    """Pure text-based extraction endpoint.

    Accepts JSON {"text": "..."} and returns structured fields.
    """
    text = (payload.text or "").strip()
    if not text:
        raise HTTPException(status_code=400, detail="text must be a non-empty string")

    result = extract_ride_details(text)

    if "error" in result:
        raise HTTPException(status_code=500, detail=result["error"])

    return ExtractRideResponse(
        source=result.get("source"),
        destination=result.get("destination"),
        ride_type=result.get("ride_type"),
    )


@app.post("/transcribe")
async def transcribe_audio(file: UploadFile = File(...)):
    """End-to-end speech -> AssemblyAI -> Groq extraction.

    Mirrors the working code you provided.
    """
    try:
        if not ASSEMBLYAI_API_KEY:
            return {"error": "Server is not configured: missing ASSEMBLYAI_API_KEY"}

        audio_data = await file.read()

        # Step 1: Upload audio
        upload_response = requests.post(
            "https://api.assemblyai.com/v2/upload",
            headers=headers,
            data=audio_data,
        )

        if not upload_response.ok:
            return {
                "error": "Failed to upload audio to AssemblyAI",
                "details": upload_response.text,
            }

        upload_json = upload_response.json()
        audio_url = upload_json.get("upload_url")

        if not audio_url:
            return {
                "error": "AssemblyAI did not return an upload_url",
                "details": upload_json,
            }

        # Step 2: Request transcription
        transcript_request = {
            "audio_url": audio_url,
            "speech_models": ["universal-2"],
        }

        transcript_response = requests.post(
            "https://api.assemblyai.com/v2/transcript",
            json=transcript_request,
            headers=headers,
        )

        if not transcript_response.ok:
            return {
                "error": "Failed to request transcription from AssemblyAI",
                "details": transcript_response.text,
            }

        transcript_json = transcript_response.json()
        transcript_id = transcript_json.get("id")

        if not transcript_id:
            return {
                "error": "AssemblyAI did not return a transcription id",
                "details": transcript_json,
            }

        # Step 3: Polling (with timeout)
        max_wait_seconds = 60
        start_time = time.time()

        while True:
            polling_response = requests.get(
                f"https://api.assemblyai.com/v2/transcript/{transcript_id}",
                headers=headers,
            )

            if not polling_response.ok:
                return {
                    "error": "Error while polling AssemblyAI for transcript",
                    "details": polling_response.text,
                }

            result = polling_response.json()
            status = result.get("status")

            if status == "completed":
                text = result.get("text")
                confidence = result.get("confidence")

                ride_details = extract_ride_details(text or "")

                return {
                    "transcript": text,
                    "confidence": confidence,
                    "ride_details": ride_details,
                }

            elif status == "error":
                return {"error": result}

            if time.time() - start_time > max_wait_seconds:
                return {"error": "Transcription timed out", "details": result}

            time.sleep(2)

    except Exception as e:  # pragma: no cover - safety net
        return {"error": str(e)}
