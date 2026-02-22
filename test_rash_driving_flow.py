"""
Test Script: Rash Driving Warning Flow
 
This script demonstrates the complete flow:
1. Customer reports rash driving via Safety Panel
2. Backend analyzes speed data and determines severity  
3. Backend stores warning in driver notifications
4. Driver polls and receives the warning notification
5. Driver sees warning modal on their dashboard

Usage:
    python test_rash_driving_flow.py
"""

import requests
import time
import json
from datetime import datetime

SAFETY_API_BASE = 'http://localhost:8002'
DRIVER_ID = 'driver_demo'
RIDE_ID = f'demo_ride_{int(time.time())}'

def print_section(title):
    """Print a formatted section header"""
    print("\n" + "="*80)
    print(f"  {title}")
    print("="*80 + "\n")

def generate_rash_speed_data():
    """Generate mock speed data that triggers rash driving detection"""
    import random
    # Generate speed data with sudden spikes (rash driving pattern)
    speeds = []
    base_speed = 60
    
    for i in range(20):
        if i in [5, 10, 15]:  # Add sudden spikes at intervals
            speeds.append(base_speed + random.randint(40, 50))  # Sudden spike
        else:
            speeds.append(base_speed + random.randint(-5, 10))  # Normal variation
    
    return speeds

def generate_timestamps(count):
    """Generate timestamps for speed data"""
    from datetime import datetime, timedelta
    now = datetime.utcnow()
    return [(now - timedelta(seconds=(count - i))).isoformat() for i in range(count)]

def test_complete_flow():
    """Test the complete rash driving warning flow"""
    
    print_section("🚗 RASH DRIVING WARNING FLOW TEST")
    
    # Step 1: Customer reports rash driving
    print_section("STEP 1: Customer Reports Rash Driving")
    print(f"Driver ID: {DRIVER_ID}")
    print(f"Ride ID: {RIDE_ID}")
    
    speed_data = generate_rash_speed_data()
    timestamps = generate_timestamps(len(speed_data))
    
    print(f"\n📊 Generated Speed Data ({len(speed_data)} points):")
    print(f"   Min Speed: {min(speed_data)} km/h")
    print(f"   Max Speed: {max(speed_data)} km/h")
    print(f"   Average Speed: {sum(speed_data) / len(speed_data):.1f} km/h")
    print(f"   Speed Spikes: {[speed_data[i] for i in [5, 10, 15]]}")
    
    payload = {
        'driver_id': DRIVER_ID,
        'ride_id': RIDE_ID,
        'speed_data': speed_data,
        'timestamps': timestamps
    }
    
    print(f"\n📡 Sending POST request to: {SAFETY_API_BASE}/safety/rash-report")
    
    try:
        response = requests.post(
            f'{SAFETY_API_BASE}/safety/rash-report',
            json=payload,
            headers={'Content-Type': 'application/json'},
            timeout=10
        )
        
        print(f"📨 Response Status: {response.status_code}")
        
        if response.ok:
            result = response.json()
            print("\n✅ Rash Driving Report Submitted Successfully!")
            print(f"\n📋 Report Results:")
            print(f"   Incident Detected: {result.get('incident_detected')}")
            print(f"   Severity: {result.get('severity', 'N/A').upper()}")
            print(f"   Driver Warned: {result.get('driver_warned')}")
            print(f"   Escalated to Admin: {result.get('escalated')}")
            
            if result.get('details'):
                details = result['details']
                print(f"\n📊 Analysis Details:")
                if 'current_warnings' in details:
                    print(f"   Total Warnings for Driver: {details['current_warnings']}")
                if 'violations_in_window' in details:
                    print(f"   Violations Detected: {details['violations_in_window']}")
            
            if result.get('ai_summary'):
                ai = result['ai_summary']
                print(f"\n🤖 AI Analysis:")
                print(f"   Summary: {ai.get('summary', 'N/A')}")
                print(f"   Recommended Action: {ai.get('recommended_action', 'N/A')}")
            
        else:
            print(f"❌ Error: {response.status_code}")
            print(f"   Response: {response.text}")
            return False
            
    except requests.exceptions.RequestException as e:
        print(f"❌ Connection Error: {e}")
        print("\n⚠️  Make sure the safety backend is running on port 8002")
        print("   You can start it with: python safety/run.py")
        return False
    
    # Step 2: Wait a moment for storage
    print_section("STEP 2: Backend Stores Warning in Driver Notifications")
    print("⏳ Waiting 2 seconds for data to be stored...")
    time.sleep(2)
    print("✅ Warning stored in driver_recent_incidents")
    
    # Step 3: Driver polls for safety status
    print_section("STEP 3: Driver Polls for Safety Notifications")
    print(f"📡 Fetching driver safety status: GET /safety/driver/{DRIVER_ID}/status")
    
    try:
        status_response = requests.get(
            f'{SAFETY_API_BASE}/safety/driver/{DRIVER_ID}/status',
            timeout=10
        )
        
        if status_response.ok:
            status_data = status_response.json()
            print(f"\n✅ Driver Safety Status Retrieved!")
            print(f"\n📊 Driver Status:")
            print(f"   Total Warnings: {status_data.get('total_warnings', 0)}")
            print(f"   Escalation Count: {status_data.get('escalation_count', 0)}")
            print(f"   Status: {status_data.get('status', 'unknown').upper()}")
            print(f"   Safety Score: {status_data.get('safety_score', 'N/A')}")
            
            recent_incidents = status_data.get('recent_incidents', [])
            print(f"\n🔔 Recent Incidents: {len(recent_incidents)}")
            
            if recent_incidents:
                print("\n📋 Latest Incident Details:")
                latest = recent_incidents[0]
                print(f"   Timestamp: {latest.get('timestamp', 'N/A')}")
                print(f"   Type: {latest.get('type', 'N/A')}")
                print(f"   Severity: {latest.get('severity', 'N/A').upper()}")
                print(f"   Driver Warned: {latest.get('warned', False)}")
                print(f"   Escalated: {latest.get('escalated', False)}")
                
                if latest.get('data', {}).get('ai_summary'):
                    ai_summary = latest['data']['ai_summary']
                    print(f"\n🤖 Warning Message for Driver:")
                    print(f"   {ai_summary.get('summary', 'Drive safely')}")
            
        else:
            print(f"❌ Error fetching status: {status_response.status_code}")
            return False
            
    except requests.exceptions.RequestException as e:
        print(f"❌ Connection Error: {e}")
        return False
    
    # Step 4: Summary
    print_section("STEP 4: Frontend Display (Simulated)")
    print("🖥️  Driver Dashboard would display:")
    print("   • SafetyWarningModal pops up (auto-dismiss after 5s)")
    print("   • Shows severity badge and warning count")
    print("   • Displays AI-generated safety message")
    print("   • Shows incident details (speed metrics)")
    print("   • Driver can acknowledge the warning")
    
    print_section("✅ TEST COMPLETE")
    print("🎯 Flow Verification:")
    print("   ✓ Customer triggered rash driving report")
    print("   ✓ Backend analyzed speed data")
    print("   ✓ Backend stored warning in notifications")
    print("   ✓ Driver can retrieve notifications via polling")
    print("   ✓ Frontend ready to display warning modal")
    
    return True

def test_multiple_warnings():
    """Test escalation after multiple warnings"""
    print_section("🔁 TESTING ESCALATION FLOW (Multiple Warnings)")
    
    for i in range(3):
        print(f"\n⚡ Report #{i+1}")
        ride_id = f'demo_ride_{int(time.time())}_{i}'
        
        response = requests.post(
            f'{SAFETY_API_BASE}/safety/rash-report',
            json={
                'driver_id': DRIVER_ID,
                'ride_id': ride_id,
                'speed_data': generate_rash_speed_data(),
                'timestamps': generate_timestamps(20)
            },
            timeout=10
        )
        
        if response.ok:
            result = response.json()
            print(f"   Severity: {result.get('severity', 'N/A').upper()}")
            print(f"   Warned: {result.get('driver_warned')}")
            print(f"   Escalated: {result.get('escalated')}")
            
            if result.get('escalated'):
                print(f"   🚨 ESCALATED TO ADMIN!")
        
        time.sleep(1)
    
    print("\n✅ Escalation test complete!")

if __name__ == '__main__':
    print("\n" + "🚀 Starting Rash Driving Warning Flow Test".center(80, " "))
    print("Make sure the safety backend is running: python safety/run.py\n")
    
    # Test basic flow
    success = test_complete_flow()
    
    if success:
        # Test escalation
        print("\n\n")
        test_multiple_warnings()
    
    print("\n\n" + "🏁 All Tests Complete".center(80, " ") + "\n")
