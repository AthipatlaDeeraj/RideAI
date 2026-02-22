"""
OCR Service using OpenRouter (Gemini/GPT-4o) for text extraction
"""
import base64
import httpx
from typing import Dict, Any
from ..config import OPENROUTER_API_KEY, OPENROUTER_MODEL, OPENROUTER_BASE_URL

class OCRService:
    """OpenRouter Multimodal OCR service"""
    
    def __init__(self):
        """Initialize OCR service"""
        print(f"[OCR] Initializing OpenRouter OCR Service...")
        
        if not OPENROUTER_API_KEY:
            print("[WARNING] OpenRouter API Key not configured. Using mock mode.")
            self.api_key = None
        else:
            self.api_key = OPENROUTER_API_KEY
            print(f"[SUCCESS] OpenRouter OCR Service ready with model: {OPENROUTER_MODEL}")
            
    async def extract_text_from_image(self, image_path: str) -> Dict[str, Any]:
        """
        Extract text from license image using OpenRouter multimodal model
        
        Args:
            image_path: Path to the license image file
            
        Returns:
            Dict with extracted_text and confidence
        """
        # Mock mode if credentials not configured
        if not self.api_key:
            return await self._mock_ocr(image_path)
            
        print(f"[OCR] Processing image with OpenRouter: {image_path}")
        
        try:
            # 1. Encode image to base64
            with open(image_path, "rb") as image_file:
                encoded_string = base64.b64encode(image_file.read()).decode('utf-8')
            
            # Determine mime type
            file_ext = image_path.lower().split('.')[-1]
            mime_type = "image/jpeg" if file_ext in ['jpg', 'jpeg'] else "image/png"
            if file_ext == 'webp': mime_type = "image/webp"

            # 2. Prepare request to OpenRouter
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "HTTP-Referer": "https://ride-aggregator.local",
                "X-Title": "Ride Aggregator OCR",
                "Content-Type": "application/json"
            }
            
            payload = {
                "model": OPENROUTER_MODEL,
                "messages": [
                    {
                        "role": "user",
                        "content": [
                            {
                                "type": "text",
                                "text": "Extract all text from this driving license image. Format the output cleanly. Identify key fields like Name, License Number, Date of Birth, Validity, etc. Just return the text content."
                            },
                            {
                                "type": "image_url",
                                "image_url": {
                                    "url": f"data:{mime_type};base64,{encoded_string}"
                                }
                            }
                        ]
                    }
                ],
                "temperature": 0.1
            }
            
            # 3. Call API
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.post(
                    f"{OPENROUTER_BASE_URL}/chat/completions",
                    headers=headers,
                    json=payload
                )
                
                if response.status_code != 200:
                    print(f"[ERROR] OpenRouter API Error: {response.status_code} - {response.text}")
                    return await self._mock_ocr(image_path)
                
                result = response.json()
                content = result['choices'][0]['message']['content']
                
                print(f"[OCR] Extracted text successfully")
                return {
                    "extracted_text": content,
                    "confidence": 0.95  # LLMs don't typically give OCR confidence, assuming high
                }
                
        except Exception as e:
            print(f"[ERROR] OCR Extraction failed: {e}")
            return await self._mock_ocr(image_path)

    async def _mock_ocr(self, image_path: str) -> Dict[str, Any]:
        """
        Mock OCR for testing or fallback
        """
        print("[MOCK] Using MOCK OCR")
        import asyncio
        await asyncio.sleep(1)
        
        mock_text = """
        DRIVING LICENSE
        License No: DL-1234567890
        Name: JOHN DOE
        Valid Till: 31/12/2040
        """
        
        return {
            "extracted_text": mock_text.strip(),
            "confidence": 0.90,
            "mock": True
        }
