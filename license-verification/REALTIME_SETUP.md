# Real-Time OCR Setup Guide

## Quick Start: Enable Real Azure OCR

### Step 1: Get Azure Computer Vision Credentials

1. **Login to Azure Portal:**
   - Visit: https://portal.azure.com/
   - Sign in with your Microsoft account

2. **Create Computer Vision Resource:**
   - Search for "Computer Vision" in the search bar
   - Click **Create**
   - Select your subscription and resource group
   - Choose a region (e.g., East US, West Europe)
   - Choose pricing tier (Free tier available: 20 calls/min, 5000 calls/month)
   - Click **Review + Create**

3. **Get Credentials:**
   - Once created, go to your Computer Vision resource
   - Click **Keys and Endpoint** in the left menu
   - Copy:
     - **Endpoint** (format: `https://<region>.api.cognitive.microsoft.com/`)
     - **Key 1** (32-character string)

### Step 2: Get OpenAI API Key

1. **Sign up for OpenAI:**
   - Visit: https://platform.openai.com/
   - Create account or sign in

2. **Create API Key:**
   - Go to: https://platform.openai.com/api-keys
   - Click **Create new secret key**
   - Give it a name (e.g., "Ride OCR")
   - Copy the key (starts with `sk-`)
   - **Important:** Save it immediately - you can't see it again!

3. **Add Credits:**
   - Go to **Billing** → **Add Payment Method**
   - Add $5-10 for testing (GPT-3.5-turbo is cheap: ~$0.001 per request)

### Step 3: Update .env File

Open `license-verification/.env` and replace:

```env
# Replace this:
AZURE_OCR_ENDPOINT=https://your-instance.cognitiveservices.azure.com/
AZURE_OCR_KEY=your-azure-ocr-key
OPENAI_API_KEY=your-openai-api-key

# With your actual credentials:
AZURE_OCR_ENDPOINT=https://eastus.api.cognitive.microsoft.com/
AZURE_OCR_KEY=a1b2c3d4e5f6g7h8i9j0k1l2m3n4o5p6
OPENAI_API_KEY=sk-proj-abc123def456ghi789jkl012mno345pqr
```

### Step 4: Restart the Service

```powershell
# Stop current service
Get-Process python | Where-Object {$_.CommandLine -like "*run.py*"} | Stop-Process -Force

# Wait a moment
Start-Sleep -Seconds 2

# Start with real credentials
cd license-verification
python run.py
```

### Step 5: Verify Real Mode

Look for these startup messages:
```
✅ Azure OCR client initialized successfully
✅ LangChain ChatOpenAI initialized successfully
```

If you see:
```
⚠️  Warning: Azure OCR credentials not configured. Using mock mode.
⚠️  Warning: OpenAI API key not configured. Using mock mode.
```
Then credentials are still invalid.

### Step 6: Test with Real Image

1. **Upload a real driving license image:**
```python
import requests

with open("real_license.jpg", "rb") as f:
    files = {"file": ("license.jpg", f, "image/jpeg")}
    data = {
        "driver_id": "driver_real_001",
        "signup_name": "John Doe"
    }
    
    response = requests.post(
        "http://localhost:8003/driver/upload-license",
        files=files,
        data=data
    )
    
    print(response.json())
```

2. **Expected response with real OCR:**
```json
{
  "status": "verified",
  "extracted_text": "<actual text from your license>",
  "confidence": 0.92,
  "ai_message": "✅ Great news! Your driving license...",
  "verified_at": "2026-02-14T15:00:00"
}
```

## Cost Estimates

### Azure Computer Vision (OCR)
- **Free Tier:** 5,000 calls/month, 20 calls/min
- **S1 Tier:** $1.00 per 1,000 transactions
- **For 1000 driver verifications:** ~$1.00/month

### OpenAI (GPT-3.5-turbo)
- **Cost:** ~$0.001 per request (friendly message)
- **For 1000 driver verifications:** ~$1.00/month

### Total Estimated Cost
- **1000 verifications/month:** ~$2.00
- **10,000 verifications/month:** ~$20.00

## Troubleshooting

### Service still shows "Mock mode"
- Check `.env` file has correct values (no `your-` prefixes)
- Verify Azure endpoint starts with `https://` and ends with `/`
- Verify OpenAI key starts with `sk-`
- Restart the service completely

### Azure OCR errors
```
Error 401: Unauthorized
```
→ Check AZURE_OCR_KEY is correct

```
Error 403: Forbidden
```
→ Check your Azure subscription is active

```
Error 429: Too Many Requests
```
→ You hit rate limit (20/min on free tier)

### OpenAI errors
```
Error 401: Incorrect API key
```
→ Verify OPENAI_API_KEY is valid

```
Error 429: Rate limit exceeded
```
→ Add billing/credits to your OpenAI account

## Switch Back to Mock Mode

To test without spending credits:

1. Edit `.env`:
```env
AZURE_OCR_ENDPOINT=mock
AZURE_OCR_KEY=mock
OPENAI_API_KEY=mock
```

2. Restart service

## Next Steps

Once real-time OCR works:
1. Follow `INTEGRATION_GUIDE.md` to integrate with main backend
2. Add OCR status check to driver login flow
3. Create frontend upload page (see `INTEGRATION_GUIDE.md`)
4. Test end-to-end driver signup → OCR → login flow
