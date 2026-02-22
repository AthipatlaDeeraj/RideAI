"""
Test script to verify Azure OCR connection
"""
import sys
sys.path.append('.')

from app.config import AZURE_OCR_ENDPOINT, AZURE_OCR_KEY

print("=" * 60)
print("Azure OCR Configuration Test")
print("=" * 60)

print(f"\n📍 AZURE_OCR_ENDPOINT: {AZURE_OCR_ENDPOINT}")
print(f"🔑 AZURE_OCR_KEY: {AZURE_OCR_KEY[:20]}...{AZURE_OCR_KEY[-10:] if len(AZURE_OCR_KEY) > 30 else ''}")
print(f"   Key length: {len(AZURE_OCR_KEY)} characters")

# Check validation logic
is_endpoint_valid = (
    AZURE_OCR_ENDPOINT and 
    not AZURE_OCR_ENDPOINT.startswith("https://your-") and
    not AZURE_OCR_ENDPOINT.endswith("placeholder")
)
is_key_valid = (
    AZURE_OCR_KEY and 
    not AZURE_OCR_KEY.startswith("your-") and
    len(AZURE_OCR_KEY) > 20
)

print(f"\n✅ Endpoint valid: {is_endpoint_valid}")
print(f"✅ Key valid: {is_key_valid}")

# Try to initialize Azure client
try:
    from azure.cognitiveservices.vision.computervision import ComputerVisionClient
    from msrest.authentication import CognitiveServicesCredentials
    
    print("\n📦 Azure SDK imported successfully")
    
    credentials = CognitiveServicesCredentials(AZURE_OCR_KEY)
    client = ComputerVisionClient(AZURE_OCR_ENDPOINT, credentials)
    
    print("✅ Azure OCR client initialized successfully!")
    print(f"   Client endpoint: {client.config.endpoint}")
    
except Exception as e:
    print(f"❌ Failed to initialize Azure OCR client:")
    print(f"   Error: {e}")
    print(f"   Error type: {type(e).__name__}")

print("\n" + "=" * 60)
