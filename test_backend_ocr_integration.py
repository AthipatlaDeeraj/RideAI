"""
Test script for Backend OCR Integration
Tests the complete flow from signup to login with OCR verification
"""

import requests
import json
from pathlib import Path

# Configuration
MAIN_BACKEND = "http://localhost:9000"
OCR_SERVICE = "http://localhost:8003"

def print_section(title):
    print("\n" + "="*60)
    print(f"  {title}")
    print("="*60)

def test_driver_signup():
    """Test driver signup with OCR initialization"""
    print_section("1. Testing Driver Signup")
    
    # Prepare test data
    data = {
        "name": "Test Driver OCR",
        "phone": "+1234567899",  # Use unique phone
        "password": "test123",
        "driving_license": "DL987654",
        "vehicle_number": "TEST999",
        "vehicle_type": "sedan"
    }
    
    # Create dummy profile photo
    files = {
        "profile_photo": ("test.jpg", b"fake image data", "image/jpeg")
    }
    
    try:
        response = requests.post(
            f"{MAIN_BACKEND}/auth/signup/driver",
            data=data,
            files=files
        )
        
        print(f"Status: {response.status_code}")
        
        if response.status_code == 201:
            result = response.json()
            driver_id = result["user"]["id"]
            ocr_status = result["user"]["ocr_status"]
            
            print(f"Driver ID: {driver_id}")
            print(f"Initial OCR Status: {ocr_status}")
            print(f"Driver Name: {result['user']['name']}")
            
            return driver_id
        else:
            print(f"Error: {response.text}")
            return None
            
    except Exception as e:
        print(f"Exception: {e}")
        return None

def test_upload_instructions(driver_id):
    """Test getting OCR upload instructions"""
    print_section("2. Testing OCR Upload Instructions")
    
    try:
        response = requests.get(
            f"{MAIN_BACKEND}/auth/ocr-upload-info/{driver_id}"
        )
        
        print(f"Status: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            print(f"Driver Name: {result['driver_name']}")
            print(f"OCR Status: {result['ocr_status']}")
            print(f"Upload URL: {result['upload_url']}")
            print(f"Instructions: {result['instructions'][:80]}...")
            print(f"Required Params: {result['required_params']}")
            
            return result
        else:
            print(f"Error: {response.text}")
            return None
            
    except Exception as e:
        print(f"Exception: {e}")
        return None

def test_login_before_ocr(phone):
    """Test that login is blocked before OCR verification"""
    print_section("3. Testing Login (Before OCR)")
    
    data = {
        "phone": phone,
        "password": "test123"
    }
    
    try:
        response = requests.post(
            f"{MAIN_BACKEND}/auth/login",
            json=data
        )
        
        print(f"Status: {response.status_code}")
        
        if response.status_code == 403:
            print("PASS: Login correctly blocked for unverified driver")
            result = response.json()
            print(f"Error Message: {result['detail'][:100]}...")
        elif response.status_code == 200:
            print("FAIL: Login should be blocked for unverified driver")
        else:
            print(f"Error: {response.text}")
            
    except Exception as e:
        print(f"Exception: {e}")

def test_ocr_upload(driver_id, signup_name):
    """Test uploading license to OCR service"""
    print_section("4. Testing License Upload to OCR Service")
    
    # Check if OCR service is running
    try:
        health = requests.get(f"{OCR_SERVICE}/", timeout=2)
        if health.status_code != 200:
            print("ERROR: OCR service is not running on port 8003")
            print("Please start it with: cd license-verification && python run.py")
            return False
    except:
        print("ERROR: Cannot connect to OCR service on port 8003")
        print("Please start it with: cd license-verification && python run.py")
        return False
    
    # For this test, we'll use a dummy image
    # In real scenario, use actual license image
    print("Note: Using dummy image for testing")
    print("For real testing, replace with actual license image")
    
    data = {
        "driver_id": driver_id,
        "signup_name": signup_name
    }
    
    files = {
        "license_image": ("license.jpg", b"fake license image", "image/jpeg")
    }
    
    try:
        response = requests.post(
            f"{OCR_SERVICE}/driver/upload-license",
            data=data,
            files=files
        )
        
        print(f"Status: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            print(f"OCR Status: {result['status']}")
            print(f"Message: {result['message']}")
            if result.get('ai_message'):
                print(f"AI Message: {result['ai_message'][:80]}...")
            
            return result['status'] == 'verified'
        else:
            print(f"Error: {response.text}")
            return False
            
    except Exception as e:
        print(f"Exception: {e}")
        return False

def test_sync_ocr_status(driver_id):
    """Test syncing OCR status from OCR service to main database"""
    print_section("5. Testing OCR Status Sync")
    
    try:
        response = requests.post(
            f"{MAIN_BACKEND}/auth/sync-ocr-status/{driver_id}"
        )
        
        print(f"Status: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            print(f"Message: {result['message']}")
            
            driver = result['driver']
            print(f"Driver OCR Status: {driver['ocr_status']}")
            print(f"OCR Confidence: {driver.get('ocr_confidence', 'N/A')}")
            if driver.get('ocr_ai_message'):
                print(f"AI Message: {driver['ocr_ai_message'][:80]}...")
            
            return driver['ocr_status']
        else:
            print(f"Error: {response.text}")
            return None
            
    except Exception as e:
        print(f"Exception: {e}")
        return None

def test_login_after_ocr(phone, expected_success=True):
    """Test login after OCR verification"""
    print_section("6. Testing Login (After OCR)")
    
    data = {
        "phone": phone,
        "password": "test123"
    }
    
    try:
        response = requests.post(
            f"{MAIN_BACKEND}/auth/login",
            json=data
        )
        
        print(f"Status: {response.status_code}")
        
        if response.status_code == 200 and expected_success:
            result = response.json()
            print("PASS: Login successful after OCR verification")
            print(f"Access Token: {result['access_token'][:30]}...")
            print(f"Driver: {result['user']['name']}")
            print(f"OCR Status: {result['user']['ocr_status']}")
        elif response.status_code == 403 and not expected_success:
            print("PASS: Login correctly blocked (OCR not verified)")
        else:
            print(f"Response: {response.text}")
            
    except Exception as e:
        print(f"Exception: {e}")

def main():
    print_section("Backend OCR Integration Test Suite")
    print("This script tests the complete OCR integration flow")
    print("Make sure both services are running:")
    print("  - Main Backend: http://localhost:9000")
    print("  - OCR Service: http://localhost:8003")
    
    input("\nPress Enter to start tests...")
    
    # Test 1: Driver Signup
    driver_id = test_driver_signup()
    if not driver_id:
        print("\nERROR: Signup failed. Cannot continue tests.")
        return
    
    phone = "+1234567899"
    
    # Test 2: Get Upload Instructions
    upload_info = test_upload_instructions(driver_id)
    if not upload_info:
        print("\nWARNING: Could not get upload instructions")
    
    # Test 3: Login Before OCR (should fail)
    test_login_before_ocr(phone)
    
    # Test 4: Upload License to OCR Service
    print("\nNote: Skipping actual OCR upload in automated test")
    print("To test OCR upload manually:")
    print(f"  curl -X POST {OCR_SERVICE}/driver/upload-license \\")
    print(f"    -F 'driver_id={driver_id}' \\")
    print(f"    -F 'signup_name=Test Driver OCR' \\")
    print(f"    -F 'license_image=@/path/to/license.jpg'")
    
    ocr_verified = False  # Set to True if you manually upload
    
    # Test 5: Sync OCR Status (will fail if OCR not uploaded)
    if ocr_verified:
        ocr_status = test_sync_ocr_status(driver_id)
        
        # Test 6: Login After OCR (should succeed if verified)
        if ocr_status == "verified":
            test_login_after_ocr(phone, expected_success=True)
        else:
            test_login_after_ocr(phone, expected_success=False)
    else:
        print_section("5-6. Skipping Sync and Login Tests")
        print("Complete the OCR upload first, then run sync and login manually")
    
    print_section("Test Summary")
    print("1. Driver Signup: COMPLETED")
    print("2. OCR Upload Instructions: COMPLETED")
    print("3. Login Blocking (Before OCR): COMPLETED")
    print("4. OCR Upload: MANUAL (not automated)")
    print("5. OCR Status Sync: MANUAL (run after OCR upload)")
    print("6. Login After OCR: MANUAL (run after verification)")
    print("\nIntegration test framework ready!")
    print(f"\nDriver ID for manual testing: {driver_id}")

if __name__ == "__main__":
    main()
