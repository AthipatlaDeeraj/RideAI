"""
Test if OCR service initializes with real Azure credentials
"""
import sys
sys.path.append('.')

# First check environment variables are loaded
from app.config import AZURE_OCR_ENDPOINT, AZURE_OCR_KEY

print("=" * 70)
print("CONFIGURATION CHECK")
print("=" * 70)
print(f"Endpoint: {AZURE_OCR_ENDPOINT}")
print(f"Key (first 20 chars): {AZURE_OCR_KEY[:20]}...")
print(f"Key length: {len(AZURE_OCR_KEY)}")

# Now create the OCR service
print("\n" + "=" * 70)
print("CREATING OCR SERVICE")
print("=" * 70)

from app.services.ocr_service import OCRService
service = OCRService()

print(f"\nClient: {service.client}")
if service.client:
    print(f"Client endpoint: {service.client.config.endpoint}")
    print("\n✅ OCR Service will use REAL Azure OCR")
else:
    print("\n❌ OCR Service will use MOCK mode")

print("=" * 70)
