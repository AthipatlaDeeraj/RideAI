"""
Test getting OCR status
"""
import requests

driver_id = "test_driver_001"
url = f"http://localhost:8003/driver/ocr-status/{driver_id}"

print(f"Checking OCR status for driver: {driver_id}")
print(f"GET {url}\n")

response = requests.get(url)

print(f"Status Code: {response.status_code}")
print(f"Response:")
print(response.json())
