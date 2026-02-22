# Backend OCR Integration Guide

## Overview
The main backend (port 9000) is now integrated with the OCR verification service (port 8003) to verify driver licenses during signup.

## Architecture

```
┌─────────────────────────────────────────┐
│         Main Backend (Port 9000)         │
│  - Driver Signup (with OCR fields)       │
│  - Driver Login (checks OCR status)      │
│  - OCR Status Sync                       │
└──────────────┬──────────────────────────┘
               │ HTTP Requests
               ▼
┌─────────────────────────────────────────┐
│      OCR Service (Port 8003)             │
│  - License Upload & Extraction           │
│  - Azure OCR Processing                  │
│  - AI Validation (DeepSeek-R1)           │
└─────────────────────────────────────────┘
```

## Database Schema Changes

### User Collection (Drivers)
New OCR-related fields added to driver documents:

```javascript
{
  // Existing fields
  "phone": "+1234567890",
  "name": "John Doe",
  "role": "driver",
  "driving_license": "DL12345",
  
  // New OCR fields
  "ocr_status": "pending",           // "pending" | "verified" | "failed"
  "ocr_reason": null,                // Failure reason if failed
  "ocr_ai_message": null,            // Friendly AI message
  "ocr_verified_at": null,           // DateTime when verified
  "ocr_extracted_text": null,        // Full extracted text from license
  "ocr_confidence": null             // Confidence score (0.0 - 1.0)
}
```

## API Flow

### 1. Driver Signup
**POST** `/auth/signup/driver`

When a driver signs up:
1. Driver account created with `ocr_status: "pending"`
2. Returns driver info with OCR fields
3. Driver cannot login until OCR status is "verified"

**New Behavior:**
- All drivers start with `ocr_status: "pending"`
- OCR fields initialized to null/default values

### 2. Get OCR Upload Instructions
**GET** `/auth/ocr-upload-info/{driver_id}`

After signup, call this endpoint to get upload information:

```json
{
  "driver_id": "507f1f77bcf86cd799439011",
  "driver_name": "John Doe",
  "ocr_status": "pending",
  "upload_url": "http://localhost:8003/driver/upload-license",
  "instructions": "Please upload a clear photo of your driving license...",
  "required_params": {
    "driver_id": "507f1f77bcf86cd799439011",
    "signup_name": "John Doe"
  }
}
```

### 3. Upload License to OCR Service
**POST** `http://localhost:8003/driver/upload-license`

Frontend uploads license image with:
- `driver_id`: MongoDB ObjectId from signup
- `signup_name`: Driver's name from signup
- `license_image`: File upload (JPG/PNG)

OCR service:
1. Extracts text using Azure OCR
2. Validates license (expiry, name match)
3. Generates AI message using DeepSeek-R1
4. Stores result in memory
5. Returns verification status

### 4. Sync OCR Status to Main Database
**POST** `/auth/sync-ocr-status/{driver_id}`

After OCR service processes the license, call this to sync:
1. Fetches OCR status from OCR service
2. Updates driver document in main database
3. Returns updated driver info

**Response:**
```json
{
  "message": "OCR status synced successfully",
  "driver": {
    "id": "507f1f77bcf86cd799439011",
    "name": "John Doe",
    "ocr_status": "verified",
    "ocr_ai_message": "License verified successfully!",
    "ocr_verified_at": "2024-01-15T10:30:00",
    "ocr_confidence": 0.90,
    // ... other fields
  }
}
```

### 5. Driver Login
**POST** `/auth/login`

Login now checks OCR status:
- If `ocr_status != "verified"`: **403 Forbidden**
- Error message includes upload URL and instructions
- If verified: Login succeeds normally

**Example Error Response:**
```json
{
  "detail": "License verification required. Please upload your driving license for verification. Upload at: http://localhost:8003/driver/upload-license with driver_id=507f1f77bcf86cd799439011 and signup_name=John Doe"
}
```

## Frontend Integration Flow

### Complete Workflow

```
1. Driver Signup
   └─> POST /auth/signup/driver
       └─> Returns: driver_id, ocr_status="pending"
       
2. Get Upload Instructions
   └─> GET /auth/ocr-upload-info/{driver_id}
       └─> Returns: upload_url, instructions, required_params
       
3. Upload License Image
   └─> POST http://localhost:8003/driver/upload-license
       └─> FormData: { driver_id, signup_name, license_image }
       └─> Returns: OCR verification result
       
4. Sync Status to Main DB
   └─> POST /auth/sync-ocr-status/{driver_id}
       └─> Updates driver's OCR fields in main database
       
5. Driver Login
   └─> POST /auth/login
       └─> Checks ocr_status
       └─> If "verified": Login succeeds
       └─> If "pending"/"failed": Login blocked with error
```

## Helper Functions

### check_ocr_service_status(driver_id)
```python
async def check_ocr_service_status(driver_id: str) -> Optional[dict]:
    """
    Queries OCR service for driver's verification status
    Returns OCR data or None if service unavailable
    """
```

**Usage:**
- Called by sync endpoint to fetch OCR results
- Returns None if OCR service is down (graceful degradation)
- Timeout: 5 seconds

## Configuration

### Environment Variables

**Main Backend (.env):**
```bash
# Optional: OCR service URL (defaults to localhost:8003)
OCR_SERVICE_URL=http://localhost:8003
```

**OCR Service (license-verification/.env):**
```bash
AZURE_OCR_ENDPOINT=https://ride.cognitiveservices.azure.com/
AZURE_OCR_KEY=your_key_here
AZURE_OPENAI_ENDPOINT=https://ride-app.openai.azure.com/
AZURE_OPENAI_API_KEY=your_key_here
AZURE_OPENAI_DEPLOYMENT=DeepSeek-R1
```

## Testing

### Test Complete Flow

1. **Start both services:**
```bash
# Terminal 1: Start main backend
cd backend
python run_server.py

# Terminal 2: Start OCR service
cd license-verification
python run.py
```

2. **Register driver:**
```bash
curl -X POST http://localhost:9000/auth/signup/driver \
  -F "name=Test Driver" \
  -F "phone=+1234567890" \
  -F "password=test123" \
  -F "driving_license=DL123456" \
  -F "vehicle_number=ABC1234" \
  -F "vehicle_type=sedan" \
  -F "profile_photo=@path/to/photo.jpg"
```

3. **Get upload instructions:**
```bash
curl http://localhost:9000/auth/ocr-upload-info/{driver_id}
```

4. **Upload license (use driver_id from step 2):**
```bash
curl -X POST http://localhost:8003/driver/upload-license \
  -F "driver_id={driver_id}" \
  -F "signup_name=Test Driver" \
  -F "license_image=@path/to/license.jpg"
```

5. **Sync OCR status:**
```bash
curl -X POST http://localhost:9000/auth/sync-ocr-status/{driver_id}
```

6. **Try login (should succeed now):**
```bash
curl -X POST http://localhost:9000/auth/login \
  -H "Content-Type: application/json" \
  -d '{"phone": "+1234567890", "password": "test123"}'
```

## Error Handling

### Scenario 1: OCR Service Down
- Sync endpoint returns 503 Service Unavailable
- Login still blocks unverified drivers
- Graceful error messages to user

### Scenario 2: License Validation Failed
- OCR service returns `status: "failed"`
- Sync updates `ocr_status: "failed"` in database
- Login blocked with reason in `ocr_ai_message`
- Driver can re-upload license

### Scenario 3: Invalid Image
- OCR service returns validation error
- Frontend shows upload error
- Driver prompted to upload valid image

## Security Considerations

1. **Driver ID Validation:**
   - All endpoints validate driver_id is valid ObjectId
   - Only drivers can access their own OCR data

2. **Service Communication:**
   - OCR service runs on localhost (not exposed publicly)
   - Consider adding API key authentication between services in production

3. **File Upload:**
   - Profile photos limited to image types
   - License images validated by OCR service
   - File size limits enforced

## Production Deployment

### Recommendations

1. **Service URLs:**
   - Update OCR_SERVICE_URL to internal service address
   - Use HTTPS for all communication

2. **Database Sync:**
   - Consider webhook from OCR service to auto-sync status
   - Add retry logic for failed syncs

3. **Monitoring:**
   - Track OCR service availability
   - Alert on sync failures
   - Monitor verification success rates

4. **Webhooks (Future Enhancement):**
```python
# OCR service calls back when verification completes
POST http://main-backend/webhooks/ocr-completed
{
  "driver_id": "...",
  "status": "verified",
  "confidence": 0.90
}
```

## API Reference Summary

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/auth/signup/driver` | POST | Register driver (OCR pending) |
| `/auth/ocr-upload-info/{driver_id}` | GET | Get upload instructions |
| `/auth/sync-ocr-status/{driver_id}` | POST | Sync OCR results to DB |
| `/auth/login` | POST | Login (checks OCR status) |
| `http://localhost:8003/driver/upload-license` | POST | Upload license (OCR service) |
| `http://localhost:8003/driver/ocr-status/{driver_id}` | GET | Check OCR status (OCR service) |

## Troubleshooting

### Issue: Login still works without OCR verification
**Solution:** Ensure main backend has latest code with OCR check in login endpoint

### Issue: Sync fails with 503
**Solution:** Verify OCR service is running on port 8003

### Issue: OCR status always "pending"
**Solution:** 
1. Check OCR service logs for errors
2. Verify Azure credentials in OCR service .env
3. Ensure license image is clear and readable

### Issue: httpx import error
**Solution:** Install httpx in main backend:
```bash
pip install httpx
```

## Next Steps

1. **Frontend Integration:**
   - Create upload page after driver signup
   - Show OCR status on driver dashboard
   - Display AI messages to users

2. **Admin Dashboard:**
   - View all driver OCR statuses
   - Manual override for edge cases
   - OCR analytics and metrics

3. **Enhanced Features:**
   - Automatic retry for failed verifications
   - License expiry reminders
   - Multi-document verification (registration, insurance)
