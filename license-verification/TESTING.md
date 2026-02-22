# Testing the OCR Verification Service

## Quick Start

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Set up .env file:**
   ```bash
   cp .env.example .env
   # Edit .env with your API keys
   ```

3. **Run the service:**
   ```bash
   python run.py
   ```

Service runs on: http://localhost:8003

## Test Cases

### 1. Upload Valid License (Mock Mode)

**Without Azure credentials**, the service uses mock OCR that always returns valid license text.

```bash
curl -X POST http://localhost:8003/driver/upload-license \
  -F "file=@test_license.jpg" \
  -F "driver_id=driver_001" \
  -F "signup_name=John Doe"
```

**Expected Response:**
```json
{
  "status": "verified",
  "reason": "All validation checks passed successfully",
  "ai_message": "✅ Great news! Your driving license has been successfully verified...",
  "extracted_text": "DRIVING LICENSE\nGovernment of India\n...",
  "confidence": 0.95,
  "verified_at": "2024-01-15T10:30:00.123456"
}
```

### 2. Upload License with Different Name

```bash
curl -X POST http://localhost:8003/driver/upload-license \
  -F "file=@license.jpg" \
  -F "driver_id=driver_002" \
  -F "signup_name=Jane Smith"
```

**Expected Response:**
```json
{
  "status": "failed",
  "reason": "Name on license doesn't match signup name (similarity: 0%)",
  "ai_message": "❌ The name on your driving license doesn't match...",
  "extracted_text": "...",
  "confidence": 0.95,
  "verified_at": null
}
```

### 3. Check OCR Status

```bash
curl http://localhost:8003/driver/ocr-status/driver_001
```

**Response:**
```json
{
  "driver_id": "driver_001",
  "ocr_status": "verified",
  "ocr_reason": "All validation checks passed successfully",
  "ocr_ai_message": "✅ Great news! Your driving license has been successfully verified...",
  "ocr_verified_at": "2024-01-15T10:30:00.123456"
}
```

### 4. Check Status for Driver Without Upload

```bash
curl http://localhost:8003/driver/ocr-status/driver_999
```

**Response:**
```json
{
  "driver_id": "driver_999",
  "ocr_status": "pending",
  "ocr_reason": null,
  "ocr_ai_message": "License verification pending. Please upload your driving license.",
  "ocr_verified_at": null
}
```

### 5. Reset OCR Status (For Testing)

```bash
curl -X DELETE http://localhost:8003/driver/reset-ocr/driver_001
```

**Response:**
```json
{
  "message": "OCR status reset for driver driver_001"
}
```

## Testing with Real Azure OCR

To test with actual Azure OCR:

1. **Get Azure Computer Vision credentials:**
   - Go to Azure Portal
   - Create a Computer Vision resource
   - Copy endpoint and key

2. **Update .env:**
   ```bash
   AZURE_OCR_ENDPOINT=https://your-instance.cognitiveservices.azure.com/
   AZURE_OCR_KEY=your-actual-key
   ```

3. **Upload a real license image:**
   ```bash
   curl -X POST http://localhost:8003/driver/upload-license \
     -F "file=@real_license.jpg" \
     -F "driver_id=driver_real" \
     -F "signup_name=Your Name"
   ```

## Testing LangChain Integration

To verify LangSmith tracing is working:

1. **Set up OpenAI and LangSmith:**
   ```bash
   OPENAI_API_KEY=sk-...
   LANGCHAIN_TRACING_V2=true
   LANGCHAIN_API_KEY=ls__...
   LANGCHAIN_PROJECT=ride-ocr-demo
   ```

2. **Make an OCR request:**
   ```bash
   curl -X POST http://localhost:8003/driver/upload-license \
     -F "file=@license.jpg" \
     -F "driver_id=driver_langchain" \
     -F "signup_name=John Doe"
   ```

3. **Check LangSmith dashboard:**
   - Go to https://smith.langchain.com/
   - Open project: `ride-ocr-demo`
   - You should see the OCR explanation call traced

## API Documentation

Interactive API docs available at:
- **Swagger UI:** http://localhost:8003/docs
- **ReDoc:** http://localhost:8003/redoc

## Test Images

Create test license images with these requirements:

**Valid License:**
- Contains "DRIVING LICENSE" or "DL" text
- Has a license number (e.g., "DL-1234567890")
- Shows name: "JOHN DOE"
- Has "Valid Till: 31/12/2040" (future date)

**Expired License:**
- Same as above but "Valid Till: 31/12/2019" (past date)

**Invalid License:**
- Missing license number
- Or unclear text
- Or different name

## Common Issues

**Issue:** `AZURE_OCR_ENDPOINT not configured`
- **Solution:** Service works in mock mode. For real OCR, add Azure credentials.

**Issue:** `OPENAI_API_KEY not configured`
- **Solution:** Service uses fallback messages. For LangChain, add OpenAI key.

**Issue:** `Name doesn't match`
- **Solution:** Ensure signup_name matches name on license (case-insensitive).

**Issue:** `License expired`
- **Solution:** Upload a license with future expiry date.

## Next Steps

After testing here, follow `INTEGRATION_GUIDE.md` to connect this service to your main backend.
