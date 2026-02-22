"""
Diagnostic script to check if Azure OCR is correctly initialized in the service
"""
import sys
sys.path.append('.')

# Import the actual OCR service that the app uses
from app.services.ocr_service import OCRService

print("=" * 70)
print("OCR Service Diagnostic")
print("=" * 70)

# Create an instance (same as the app does)
service = OCRService()

# Check if client is initialized
print(f"\n📊 Service client status: {service.client}")
print(f"   Client type: {type(service.client)}")

if service.client is None:
    print("\n❌ Client is None - service will use MOCK mode")
    print("   Possible reasons:")
    print("   1. Azure SDK not installed")
    print("   2. Credentials are placeholder/invalid")
    print("   3. Error during client initialization")
else:
    print("\n✅ Client initialized successfully")
    print(f"   Endpoint: {service.client.config.endpoint}")

# Test the extract method with a dummy file
import asyncio

async def test_extract():
    # Create a test file
    test_file = "diagnostic_test.jpg"
    with open(test_file, "wb") as f:
        f.write(b'\xff\xd8\xff\xe0' + b'\x00' * 1000)
    
    print(f"\n🧪 Testing OCR extraction...")
    result = await service.extract_text_from_image(test_file)
    
    print(f"\n📄 Result:")
    print(f"   Confidence: {result.get('confidence', 0)}")
    print(f"   Text length: {len(result.get('extracted_text', ''))}")
    print(f"   Is mock: {result.get('mock', False)}")
    if result.get('error'):
        print(f"   Error: {result.get('error')}")
    
    # Clean up
    import os
    if os.path.exists(test_file):
        os.remove(test_file)

# Run the async test
asyncio.run(test_extract())

print("\n" + "=" * 70)
