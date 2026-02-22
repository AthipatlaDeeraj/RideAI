"""
Test Azure OCR with an actual uploaded file
"""
import sys
import asyncio
sys.path.append('.')

from app.services.ocr_service import OCRService

async def test_ocr():
    # Use one of the uploaded license images
    test_file = "uploads/licenses/DVR_123_20260214_165625_dlicence-fake.png"
    
    print("="*70)
    print("Testing Azure OCR with Real Uploaded File")
    print("="*70)
    print(f"\nFile: {test_file}")
    
    # Initialize service
    print("\n[1] Initializing OCR Service...")
    service = OCRService()
    
    print(f"\n[2] Client status: {service.client}")
    
    if service.client is None:
        print("   [WARNING] Client is None - will use MOCK mode")
    else:
        print(f"   [SUCCESS] Client initialized")
        print(f"   Endpoint: {service.client.config.endpoint}")
    
    # Test extraction
    print(f"\n[3] Extracting text from image...")
    result = await service.extract_text_from_image(test_file)
    
    print("\n" + "="*70)
    print("RESULT:")
    print("="*70)
    print(f"Confidence: {result.get('confidence', 0)}")
    print(f"Error: {result.get('error', 'None')}")
    print(f"Is Mock: {result.get('mock', False)}")
    print(f"\nExtracted Text ({len(result.get('extracted_text', ''))} chars):")
    print("-"*70)
    print(result.get('extracted_text', ''))
    print("="*70)

if __name__ == "__main__":
    asyncio.run(test_ocr())
