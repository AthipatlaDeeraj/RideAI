#!/usr/bin/env python3
# Test the complete OTP flow
import requests
import json

print('🧪 Testing Complete OTP Flow')
print('=' * 40)

# Step 1: Customer creates a ride
print('1️⃣ Customer creates ride...')
ride_data = {
    'pickup_location': {
        'address': 'Customer Pickup Location',
        'latitude': 12.9716,
        'longitude': 77.5946
    },
    'dropoff_location': {
        'address': 'Customer Drop Location',
        'latitude': 12.9352,
        'longitude': 77.6245
    },
    'ride_type': 'car',
    'passenger_count': 1,
    'estimated_fare': 150,
    'distance_km': 5.0
}

response = requests.post('http://localhost:9000/api/v1/customer/rides/demo', json=ride_data)
if response.status_code == 200:
    ride = response.json()
    ride_id = ride['id']
    print(f'   ✅ Customer ride created: {ride_id}')
    print(f'   Status: {ride.get("status", "unknown")}')
    
    # Step 2: Driver accepts ride (generates OTP) 
    print('\n2️⃣ Driver accepts ride (OTP generated)...')
    accept_response = requests.post(f'http://localhost:9000/api/v1/driver/rides/{ride_id}/accept/demo')
    if accept_response.status_code == 200:
        accept_data = accept_response.json()
        otp = accept_data['ride']['otp']
        print(f'   ✅ Driver accepted ride')
        print(f'   🔑 OTP generated: {otp}')
        
        # Step 3: Customer gets ride status (should see OTP)
        print('\n3️⃣ Customer checks ride status (should see OTP)...')
        status_response = requests.get(f'http://localhost:9000/api/v1/rides/{ride_id}/demo')
        if status_response.status_code == 200:
            status_data = status_response.json()
            customer_otp = status_data.get('otp')
            print(f'   ✅ Customer sees OTP: {customer_otp}')
            print(f'   Status: {status_data.get("status")}')
            
            # Step 4: Customer shares OTP with driver verbally
            print(f'\n4️⃣ Customer tells driver: "My OTP is {customer_otp}"')
            
            # Step 5: Driver enters customer's OTP and validates
            print('\n5️⃣ Driver enters customer OTP and validates...')
            verify_response = requests.post(f'http://localhost:9000/api/v1/driver/rides/{ride_id}/verify-otp', 
                                          json={'otp': customer_otp})
            if verify_response.status_code == 200:
                verify_data = verify_response.json()
                print(f'   ✅ Driver validation: {verify_data["message"]}')
                print(f'   Valid: {verify_data["valid"]}')
                print(f'   New status: {verify_data["ride_status"]}')
                
                print('\n🎉 Complete OTP Flow Test: SUCCESS!')
                print('✅ Customer receives OTP')
                print('✅ Driver enters customer OTP') 
                print('✅ OTP validation works')
            else:
                print(f'   ❌ OTP validation failed: {verify_response.text}')
        else:
            print(f'   ❌ Customer status check failed: {status_response.text}')
    else:
        print(f'   ❌ Driver accept failed: {accept_response.text}')
else:
    print(f'❌ Ride creation failed: {response.text}')