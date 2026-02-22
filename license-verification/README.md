# Driver License OCR Verification Module

Simple OCR-based driver license verification using Azure OCR + LangChain.

## Features

- Azure OCR text extraction
- Basic validation (expiry, license number, name matching)
- LangChain-powered friendly explanations
- LangSmith tracing enabled
- Minimal integration with existing backend

## Setup

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Set environment variables:
```bash
# Azure OCR
AZURE_OCR_ENDPOINT=https://your-instance.cognitiveservices.azure.com/
AZURE_OCR_KEY=your-key

# LangSmith Tracing
LANGCHAIN_TRACING_V2=true
LANGCHAIN_API_KEY=your-langsmith-key
LANGCHAIN_PROJECT=ride-ocr-demo

# OpenAI for LangChain
OPENAI_API_KEY=your-openai-key
```

3. Run the service:
```bash
python run.py
```

The service runs on port 8003 (separate from main backend on 9000).

## API Usage

### Upload License
```bash
curl -X POST http://localhost:8003/driver/upload-license \
  -F "file=@license.jpg" \
  -F "driver_id=driver_123" \
  -F "signup_name=John Doe"
```

### Check Status
```bash
curl http://localhost:8003/driver/ocr-status/driver_123
```

## Integration

To integrate with existing backend at `backend/`:

1. Update driver schema in `backend/app/schemas/auth.py`
2. Add OCR check in driver login at `backend/app/routers/auth.py`
3. Call this service from main backend when needed

See `integration_guide.md` for details.
