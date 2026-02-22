# API Quick Reference

## Test Flow: Complete Ride Lifecycle

### 1. Setup MongoDB & Start Server
```bash
# Windows
setup.bat
run.bat

# Linux/Mac
chmod +x setup.sh run.sh
./setup.sh
./run.sh
```

Server runs at: **http://localhost:8000**  
API Docs: **http://localhost:8000/docs**

---

## 2. Register Users

### Register Customer
```bash
curl -X POST http://localhost:8000/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "email": "customer@test.com",
    "phone": "+919876543210",
    "name": "Alice Customer",
    "role": "customer",
    "password": "password123"
  }'
```

**Save the `access_token` from response**

### Register Driver
```bash
curl -X POST http://localhost:8000/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "email": "driver@test.com",
    "phone": "+919876543211",
    "name": "Bob Driver",
    "role": "driver",
    "password": "password123"
  }'
```

**Save the `access_token` from response**

---

## 3. Add Driver Vehicle

```bash
curl -X POST http://localhost:8000/api/v1/driver/vehicles \
  -H "Authorization: Bearer DRIVER_TOKEN_HERE" \
  -H "Content-Type: application/json" \
  -d '{
    "vehicle_type": "sedan",
    "make": "Honda",
    "model": "City",
    "year": 2022,
    "color": "White",
    "registration_number": "MH02AB1234",
    "seating_capacity": 4
  }'
```

---

## 4. Customer Requests Ride

```bash
curl -X POST http://localhost:8000/api/v1/customer/rides \
  -H "Authorization: Bearer CUSTOMER_TOKEN_HERE" \
  -H "Content-Type: application/json" \
  -d '{
    "pickup_location": {
      "address": "Mumbai Central Station",
      "latitude": 18.9669,
      "longitude": 72.8195,
      "coordinates": [72.8195, 18.9669]
    },
    "dropoff_location": {
      "address": "Gateway of India",
      "latitude": 18.9220,
      "longitude": 72.8347,
      "coordinates": [72.8347, 18.9220]
    },
    "ride_type": "economy",
    "passenger_count": 1,
    "notes": "Please call when you arrive"
  }'
```

**Response includes:**
- `ride_id`: Save this!
- `otp`: 4-digit code (e.g., "1234")
- `status`: "searching"
- `fare`: Total fare amount

---

## 5. Driver Searches & Accepts

### Get Nearby Rides
```bash
curl -X GET "http://localhost:8000/api/v1/driver/rides/available?latitude=18.9669&longitude=72.8195&radius_km=10" \
  -H "Authorization: Bearer DRIVER_TOKEN_HERE"
```

### Accept Ride
```bash
curl -X POST http://localhost:8000/api/v1/driver/rides/RIDE_ID_HERE/accept \
  -H "Authorization: Bearer DRIVER_TOKEN_HERE"
```

**Status changes:** `searching` → `accepted`

---

## 6. Driver Starts Ride (with OTP)

```bash
curl -X POST "http://localhost:8000/api/v1/driver/rides/RIDE_ID_HERE/start?otp=1234" \
  -H "Authorization: Bearer DRIVER_TOKEN_HERE"
```

**OTP Validation:** Must match ride OTP  
**Status changes:** `accepted` → `started`

---

## 7. Driver Completes Ride

```bash
curl -X POST http://localhost:8000/api/v1/driver/rides/RIDE_ID_HERE/complete \
  -H "Authorization: Bearer DRIVER_TOKEN_HERE"
```

**Status changes:** `started` → `completed`  
**Updates:** Customer and driver `total_rides` incremented

---

## 8. Customer Rates Ride

```bash
curl -X POST http://localhost:8000/api/v1/customer/rides/RIDE_ID_HERE/rate \
  -H "Authorization: Bearer CUSTOMER_TOKEN_HERE" \
  -H "Content-Type: application/json" \
  -d '{
    "rating": 5,
    "feedback": "Excellent driver! Very professional."
  }'
```

**Updates driver's average rating automatically**

---

## 9. Check Driver Earnings

```bash
curl -X GET http://localhost:8000/api/v1/driver/earnings \
  -H "Authorization: Bearer DRIVER_TOKEN_HERE"
```

**Returns:**
- Total rides completed
- Total earnings
- Platform commission (20%)
- Net earnings
- Average fare

---

## 10. Admin Dashboard

### Register Admin
```bash
curl -X POST http://localhost:8000/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "email": "admin@rideflow.com",
    "phone": "+919876543212",
    "name": "Admin User",
    "role": "admin",
    "password": "Admin@123"
  }'
```

### Get Dashboard Stats
```bash
curl -X GET http://localhost:8000/api/v1/admin/dashboard/stats \
  -H "Authorization: Bearer ADMIN_TOKEN_HERE"
```

### Get Revenue Analytics (Last 7 Days)
```bash
curl -X GET "http://localhost:8000/api/v1/admin/analytics/revenue?days=7" \
  -H "Authorization: Bearer ADMIN_TOKEN_HERE"
```

### Verify Driver Vehicle
```bash
curl -X PUT "http://localhost:8000/api/v1/admin/drivers/DRIVER_ID/vehicles/VEHICLE_ID/verify?is_verified=true" \
  -H "Authorization: Bearer ADMIN_TOKEN_HERE"
```

---

## Environment Variables (.env)

**Critical Settings:**
```env
# MongoDB (Local)
MONGODB_URL=mongodb://localhost:27017

# MongoDB (Atlas - Cloud)
MONGODB_URL=mongodb+srv://username:password@cluster.mongodb.net/ride_aggregator?retryWrites=true&w=majority

# JWT Secret (Generate strong key)
SECRET_KEY=your-super-secret-key-minimum-32-characters-long-change-this

# CORS (Frontend URL)
FRONTEND_URL=http://localhost:5174
```

**Generate SECRET_KEY:**
```python
import secrets
print(secrets.token_urlsafe(32))
```

---

## Ride Status Flow

```
SEARCHING → ACCEPTED → STARTED → COMPLETED
            ↓           ↓           ↓
        CANCELLED   CANCELLED   (can't cancel)
```

**Status Meanings:**
- `SEARCHING`: Customer requested, waiting for driver
- `ACCEPTED`: Driver accepted, heading to pickup
- `STARTED`: Ride in progress (OTP verified)
- `COMPLETED`: Trip finished successfully
- `CANCELLED`: Cancelled by customer or driver

---

## Pricing Examples

### Economy Ride (10 km, 25 min)
```
Base Fare:     ₹50
Distance:      10 × ₹12 = ₹120
Time:          25 × ₹2  = ₹50
Ride Type:     Economy (1.0×)
Surge:         Normal (1.0×)
------------------------------
Total:         ₹220
Commission:    20% = ₹44
Driver Gets:   ₹176
```

### Premium Ride with Peak Hour Surge (15 km, 35 min, 8:30 AM)
```
Base Fare:     ₹50
Distance:      15 × ₹12 = ₹180
Time:          35 × ₹2  = ₹70
Ride Type:     Premium (1.5×)
Surge:         Peak Hour (1.5×)
------------------------------
SubTotal:      ₹300 × 1.5 × 1.5 = ₹675
Commission:    20% = ₹135
Driver Gets:   ₹540
```

---

## Common Issues & Solutions

### 1. MongoDB Connection Failed
```
pymongo.errors.ServerSelectionTimeoutError
```
**Fix:** 
- Ensure MongoDB running: `mongod` or `brew services start mongodb-community`
- Check `MONGODB_URL` in `.env`

### 2. Token Expired
```
401 Unauthorized: Token has expired
```
**Fix:** Login again to get new token

### 3. OTP Mismatch
```
400 Bad Request: Invalid OTP
```
**Fix:** Use OTP from ride response (4-digit code)

### 4. CORS Error (Frontend)
```
Access-Control-Allow-Origin header missing
```
**Fix:** Add frontend URL to `FRONTEND_URL` in `.env`

---

## Postman Collection

Import these in Postman for easy testing:

1. Create environment with:
   - `base_url`: http://localhost:8000
   - `customer_token`: (set after login)
   - `driver_token`: (set after login)
   - `admin_token`: (set after login)
   - `ride_id`: (set after creating ride)

2. Use `{{base_url}}/api/v1/auth/login` to get tokens
3. Set tokens in environment after login
4. Use `{{customer_token}}` in Authorization headers

---

## Database Inspection (MongoDB Shell)

```bash
# Connect to MongoDB
mongosh

# Use database
use ride_aggregator

# Check collections
show collections

# View users
db.users.find().pretty()

# View rides
db.rides.find().pretty()

# Count active rides
db.rides.countDocuments({status: {$in: ["searching", "accepted", "started"]}})

# Get driver earnings
db.rides.aggregate([
  {$match: {driver_id: ObjectId("YOUR_DRIVER_ID"), status: "completed"}},
  {$group: {_id: null, total: {$sum: "$fare"}, count: {$sum: 1}}}
])
```

---

## Production Checklist

- [ ] Set strong `SECRET_KEY` (32+ chars)
- [ ] Use MongoDB Atlas for cloud database
- [ ] Set `DEBUG=False` in `.env`
- [ ] Configure `FRONTEND_URL` with production domain
- [ ] Add IP whitelist in MongoDB Atlas
- [ ] Enable HTTPS/SSL
- [ ] Set up monitoring (e.g., Sentry)
- [ ] Configure backup strategy
- [ ] Add rate limiting
- [ ] Enable API logging

---

**Happy Testing! 🚀**
