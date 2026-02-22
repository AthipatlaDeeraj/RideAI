"""
Quick test for OCR upload endpoint
"""
import requests
from pathlib import Path

# Create a dummy image file for testing
test_image_path = Path("test_license.jpg")

# Create a simple dummy file if it doesn't exist
if not test_image_path.exists():
    with open(test_image_path, "wb") as f:
        # Write some dummy binary data (not a real image, but good enough for testing)
        f.write(b'\xff\xd8\xff\xe0' + b'\x00' * 1000)  # JPEG header + padding
    print(f"Created dummy test image: {test_image_path}")

# Test upload
url = "http://localhost:8003/driver/upload-license"

with open(test_image_path, "rb") as image_file:
    files = {"file": ("test_license.jpg", image_file, "image/jpeg")}
    data = {
        "driver_id": "test_driver_001",
        "signup_name": "John Doe"
    }
    
    print(f"Uploading to {url}...")
    print(f"Data: {data}")
    
    response = requests.post(url, files=files, data=data)
    
    print(f"\nStatus Code: {response.status_code}")
    print(f"Response: {response.json()}")
