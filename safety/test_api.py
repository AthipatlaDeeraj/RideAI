"""
Example usage of the Safety Monitoring API
"""
import requests
import json


BASE_URL = "http://localhost:8002"


def test_rash_driving_report():
    """Test rash driving report endpoint"""
    print("=" * 60)
    print("Testing Rash Driving Report")
    print("=" * 60)
    
    payload = {
        "driver_id": "DRV001",
        "customer_id": "CUST123",
        "complaint_text": "Driver was speeding and changing lanes dangerously",
        "ride_id": "RIDE456"
    }
    
    response = requests.post(f"{BASE_URL}/safety/rash-report", json=payload)
    print(f"\nStatus Code: {response.status_code}")
    print(f"\nResponse:")
    print(json.dumps(response.json(), indent=2))
    print()


def test_phone_usage():
    """Test phone usage detection endpoint"""
    print("=" * 60)
    print("Testing Phone Usage Detection")
    print("=" * 60)
    
    payload = {
        "driver_id": "DRV001",
        "ride_id": "RIDE456",
        "duration_seconds": 60
    }
    
    response = requests.post(f"{BASE_URL}/safety/phone-usage", json=payload)
    print(f"\nStatus Code: {response.status_code}")
    print(f"\nResponse:")
    print(json.dumps(response.json(), indent=2))
    print()


def test_driver_status():
    """Test get driver status endpoint"""
    print("=" * 60)
    print("Testing Get Driver Status")
    print("=" * 60)
    
    driver_id = "DRV001"
    response = requests.get(f"{BASE_URL}/safety/driver/{driver_id}/status")
    print(f"\nStatus Code: {response.status_code}")
    print(f"\nResponse:")
    print(json.dumps(response.json(), indent=2))
    print()


def test_multiple_incidents():
    """Test multiple incidents to trigger escalation"""
    print("=" * 60)
    print("Testing Multiple Incidents (Escalation Flow)")
    print("=" * 60)
    
    driver_id = "DRV002"
    
    # First incident
    print("\n--- Incident 1 ---")
    response = requests.post(
        f"{BASE_URL}/safety/rash-report",
        json={
            "driver_id": driver_id,
            "customer_id": "CUST200",
            "complaint_text": "Rash driving incident 1"
        }
    )
    result = response.json()
    print(f"Warned: {result['driver_warned']}, Escalated: {result['escalated']}")
    
    # Second incident
    print("\n--- Incident 2 ---")
    response = requests.post(
        f"{BASE_URL}/safety/rash-report",
        json={
            "driver_id": driver_id,
            "customer_id": "CUST201",
            "complaint_text": "Rash driving incident 2"
        }
    )
    result = response.json()
    print(f"Warned: {result['driver_warned']}, Escalated: {result['escalated']}")
    
    # Third incident - should escalate
    print("\n--- Incident 3 (Should Escalate) ---")
    response = requests.post(
        f"{BASE_URL}/safety/rash-report",
        json={
            "driver_id": driver_id,
            "customer_id": "CUST202",
            "complaint_text": "Rash driving incident 3"
        }
    )
    result = response.json()
    print(f"Warned: {result['driver_warned']}, Escalated: {result['escalated']}")
    print(f"\nFull Response:")
    print(json.dumps(result, indent=2))
    
    # Check final status
    print("\n--- Final Driver Status ---")
    response = requests.get(f"{BASE_URL}/safety/driver/{driver_id}/status")
    print(json.dumps(response.json(), indent=2))
    print()


def test_reset_warnings():
    """Test reset warnings endpoint"""
    print("=" * 60)
    print("Testing Reset Warnings")
    print("=" * 60)
    
    driver_id = "DRV002"
    response = requests.post(f"{BASE_URL}/safety/driver/{driver_id}/reset-warnings")
    print(f"\nStatus Code: {response.status_code}")
    print(f"\nResponse:")
    print(json.dumps(response.json(), indent=2))
    print()


if __name__ == "__main__":
    print("\n🚀 Safety Monitoring API - Test Suite\n")
    
    try:
        # Test root endpoint
        response = requests.get(BASE_URL)
        print(f"Server Status: ✅ Running on {BASE_URL}\n")
        
        # Run tests
        test_rash_driving_report()
        test_phone_usage()
        test_driver_status()
        test_multiple_incidents()
        test_reset_warnings()
        
        print("✅ All tests completed!")
        
    except requests.exceptions.ConnectionError:
        print(f"❌ Error: Could not connect to server at {BASE_URL}")
        print("Make sure the server is running: python run.py")
    except Exception as e:
        print(f"❌ Error: {e}")
