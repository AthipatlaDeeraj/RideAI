# Integration Guide: Connect OCR Service to Main Backend

This guide shows how to integrate the OCR verification service with your existing backend at `backend/`.

## Step 1: Update Driver Schema

**File:** `backend/app/schemas/auth.py`

Add these fields to your `SignupDriverRequest` model:

```python
from typing import Optional, Literal
from datetime import datetime

class DriverResponse(BaseModel):
    # ... existing fields ...
    
    # ADD these OCR fields:
    ocr_status: Literal["pending", "verified", "failed"] = "pending"
    ocr_reason: Optional[str] = None
    ocr_ai_message: Optional[str] = None
    ocr_verified_at: Optional[datetime] = None
```

## Step 2: Update MongoDB Driver Document

**File:** `backend/app/database.py` or wherever you create driver documents

When creating a new driver, add:

```python
driver_document = {
    # ... existing fields ...
    
    # OCR fields (default to pending)
    "ocr_status": "pending",
    "ocr_reason": None,
    "ocr_ai_message": None,
    "ocr_verified_at": None,
}
```

## Step 3: Block Unverified Drivers at Login

**File:** `backend/app/routers/auth.py`

In your driver login endpoint, add this check:

```python
from fastapi import HTTPException, status

@router.post("/driver/login")
async def driver_login(credentials: LoginRequest):
    # ... existing authentication logic ...
    
    driver = db.drivers.find_one({"email": credentials.email})
    
    # ADD THIS CHECK:
    if driver.get("ocr_status") != "verified":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail={
                "message": "Your driving license is not verified yet.",
                "ocr_status": driver.get("ocr_status", "pending"),
                "ocr_ai_message": driver.get("ocr_ai_message", 
                    "Please upload your driving license for verification.")
            }
        )
    
    # ... rest of login logic ...
    return {"access_token": token, "token_type": "bearer"}
```

## Step 4: Add OCR Service Integration (Optional)

If you want to call the OCR service from your main backend:

**File:** `backend/app/services/ocr_integration.py` (new file)

```python
import httpx
from typing import Dict

OCR_SERVICE_URL = "http://localhost:8003"

async def update_driver_ocr_status(driver_id: str):
    """Fetch OCR status from verification service"""
    async with httpx.AsyncClient() as client:
        response = await client.get(
            f"{OCR_SERVICE_URL}/driver/ocr-status/{driver_id}"
        )
        
        if response.status_code == 200:
            data = response.json()
            
            # Update driver in MongoDB
            db.drivers.update_one(
                {"_id": driver_id},
                {"$set": {
                    "ocr_status": data["ocr_status"],
                    "ocr_reason": data["ocr_reason"],
                    "ocr_ai_message": data["ocr_ai_message"],
                    "ocr_verified_at": data["ocr_verified_at"]
                }}
            )
            
            return data
```

## Step 5: Update Driver Signup Flow

**File:** `backend/app/routers/auth.py`

After driver signs up, return OCR upload instructions:

```python
@router.post("/driver/signup")
async def driver_signup(request: SignupDriverRequest):
    # ... existing signup logic ...
    
    # After creating driver
    return {
        "message": "Driver registered successfully",
        "driver_id": str(driver_id),
        "next_step": {
            "action": "upload_license",
            "endpoint": "http://localhost:8003/driver/upload-license",
            "required_fields": ["file", "driver_id", "signup_name"],
            "note": "Please upload your driving license to complete verification"
        }
    }
```

## Step 6: Add Frontend Upload Page (Optional)

**File:** `src/pages/driver/LicenseUpload.jsx` (new file)

```jsx
import { useState } from 'react';
import { Button } from '../../components/common/Button';

export const LicenseUpload = () => {
  const [file, setFile] = useState(null);
  const [uploading, setUploading] = useState(false);
  const [result, setResult] = useState(null);

  const handleUpload = async () => {
    const driverId = localStorage.getItem('driverId');
    const driverName = localStorage.getItem('driverName');
    
    const formData = new FormData();
    formData.append('file', file);
    formData.append('driver_id', driverId);
    formData.append('signup_name', driverName);
    
    setUploading(true);
    
    try {
      const response = await fetch('http://localhost:8003/driver/upload-license', {
        method: 'POST',
        body: formData
      });
      
      const data = await response.json();
      setResult(data);
    } catch (error) {
      console.error('Upload failed:', error);
    } finally {
      setUploading(false);
    }
  };

  return (
    <div className="max-w-md mx-auto p-6">
      <h2 className="text-2xl font-bold mb-4">Upload Driving License</h2>
      
      <input
        type="file"
        accept="image/*"
        onChange={(e) => setFile(e.target.files[0])}
        className="mb-4"
      />
      
      <Button
        onClick={handleUpload}
        disabled={!file || uploading}
        loading={uploading}
      >
        {uploading ? 'Uploading...' : 'Upload License'}
      </Button>
      
      {result && (
        <div className={`mt-4 p-4 rounded ${
          result.status === 'verified' ? 'bg-green-100' : 'bg-red-100'
        }`}>
          <p className="font-semibold">{result.status.toUpperCase()}</p>
          <p className="text-sm mt-2">{result.ai_message}</p>
        </div>
      )}
    </div>
  );
};
```

## Testing the Integration

1. **Start both services:**
   ```bash
   # Terminal 1: Main backend
   cd backend
   python run.py
   
   # Terminal 2: OCR service
   cd license-verification
   python run.py
   ```

2. **Test signup → upload → login flow:**
   ```bash
   # 1. Signup driver
   curl -X POST http://localhost:9000/api/v1/auth/driver/signup \
     -H "Content-Type: application/json" \
     -d '{"name":"John Doe","email":"john@example.com","password":"pass123"}'
   
   # 2. Upload license
   curl -X POST http://localhost:8003/driver/upload-license \
     -F "file=@license.jpg" \
     -F "driver_id=driver_123" \
     -F "signup_name=John Doe"
   
   # 3. Try login (should work if verified)
   curl -X POST http://localhost:9000/api/v1/auth/driver/login \
     -H "Content-Type: application/json" \
     -d '{"email":"john@example.com","password":"pass123"}'
   ```

## Summary

✅ Driver schema extended with OCR fields  
✅ Login blocked for unverified drivers  
✅ OCR service runs independently on port 8003  
✅ Main backend on port 9000 can query OCR status  
✅ Clean separation of concerns  
✅ LangSmith tracing enabled for AI explanations  

The integration is minimal and doesn't disrupt existing code!
