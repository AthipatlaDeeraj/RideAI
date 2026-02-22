# Authentication Module - Testing Guide

## Overview
The authentication module implements phone-based authentication with role-based access control for customers, drivers, and admins.

---

## API Endpoints

### 1. Customer Signup
**POST** `/api/v1/auth/signup/customer`

**Request Body (JSON):**
```json
{
  "name": "Alice Customer",
  "phone": "+919876543210",
  "password": "password123"
}
```

**Response (201 Created):**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer",
  "user": {
    "id": "65abc123...",
    "phone": "+919876543210",
    "name": "Alice Customer",
    "role": "customer",
    "is_active": true,
    "is_verified": true,
    "created_at": "2026-02-10T10:30:00",
    "profile_picture": null,
    "rating": null,
    "total_rides": 0,
    "driving_license": null,
    "vehicle_id": null
  }
}
```

**Notes:**
- Customers are **automatically verified** upon registration
- Can start requesting rides immediately

---

### 2. Driver Signup
**POST** `/api/v1/auth/signup/driver`

**Request (Multipart form-data):**

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| name | string | ✅ | Driver's full name (2-100 chars) |
| phone | string | ✅ | Phone number (+919876543210) |
| password | string | ✅ | Password (min 6 chars) |
| driving_license | string | ✅ | License number (5-50 chars) |
| vehicle_number | string | ✅ | Vehicle registration (5-20 chars) |
| vehicle_type | string | ✅ | sedan/suv/hatchback/auto/bike |
| profile_photo | file | ✅ | Image file (.jpg, .jpeg, .png, .webp) |

**cURL Example:**
```bash
curl -X POST http://localhost:8000/api/v1/auth/signup/driver \
  -F "name=Bob Driver" \
  -F "phone=+919876543211" \
  -F "password=password123" \
  -F "driving_license=DL1234567890" \
  -F "vehicle_number=MH02AB1234" \
  -F "vehicle_type=sedan" \
  -F "profile_photo=@/path/to/photo.jpg"
```

**Response (201 Created):**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer",
  "user": {
    "id": "65abc124...",
    "phone": "+919876543211",
    "name": "Bob Driver",
    "role": "driver",
    "is_active": true,
    "is_verified": false,
    "created_at": "2026-02-10T10:35:00",
    "profile_picture": "uploads/profile_photos/+919876543211_1707561300.jpg",
    "rating": null,
    "total_rides": 0,
    "driving_license": "DL1234567890",
    "vehicle_id": "65abc125..."
  }
}
```

**Important:**
- Driver `is_verified: false` → **Pending admin verification**
- Cannot accept rides until admin approves
- Profile photo saved to `uploads/profile_photos/`
- Vehicle automatically created and linked

---

### 3. Login (Phone + Password)
**POST** `/api/v1/auth/login`

**Request Body (JSON):**
```json
{
  "phone": "+919876543210",
  "password": "password123"
}
```

**Response (200 OK):**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer",
  "user": {
    "id": "65abc123...",
    "phone": "+919876543210",
    "name": "Alice Customer",
    "role": "customer",
    "is_active": true,
    "is_verified": true,
    ...
  }
}
```

**Error Cases:**
- **401**: Invalid phone number or password
- **403**: Account is deactivated

---

### 4. Get Current User
**GET** `/api/v1/auth/me`

**Headers:**
```
Authorization: Bearer <access_token>
```

**Response (200 OK):**
```json
{
  "id": "65abc123...",
  "phone": "+919876543210",
  "name": "Alice Customer",
  "role": "customer",
  "is_active": true,
  "is_verified": true,
  ...
}
```

---

### 5. Check Driver Verification Status
**GET** `/api/v1/auth/verification-status`

**Headers:**
```
Authorization: Bearer <driver_access_token>
```

**Response (200 OK):**
```json
{
  "is_verified": false,
  "message": "Pending verification - Admin approval required"
}
```

**Or (if verified):**
```json
{
  "is_verified": true,
  "message": "Verified - You can accept rides"
}
```

---

## Admin Endpoints

### 6. Approve/Reject Driver
**PUT** `/api/v1/admin/drivers/{driver_id}/verify`

**Headers:**
```
Authorization: Bearer <admin_access_token>
```

**Query Parameters:**
- `is_verified` (boolean): `true` to approve, `false` to reject
- `rejection_reason` (string, optional): Reason if rejecting

**Example (Approve):**
```bash
curl -X PUT "http://localhost:8000/api/v1/admin/drivers/65abc124.../verify?is_verified=true" \
  -H "Authorization: Bearer <admin_token>"
```

**Example (Reject):**
```bash
curl -X PUT "http://localhost:8000/api/v1/admin/drivers/65abc124.../verify?is_verified=false&rejection_reason=Invalid+license" \
  -H "Authorization: Bearer <admin_token>"
```

**Response (200 OK):**
```json
{
  "message": "Driver approved successfully",
  "driver_id": "65abc124...",
  "is_verified": true
}
```

**Notes:**
- When approving driver, their vehicle is also auto-verified
- Driver can now accept rides

---

## Authorization Rules

### Customer Endpoints
**Requires:** `role: "customer"`

- `POST /api/v1/customer/rides/estimate`
- `POST /api/v1/customer/rides`
- `GET /api/v1/customer/rides`
- `POST /api/v1/customer/rides/{id}/cancel`
- `POST /api/v1/customer/rides/{id}/rate`

**Error if not customer:**
```json
{
  "detail": "Access denied. Customer role required."
}
```

---

### Driver Endpoints
**Requires:** `role: "driver"` **AND** `is_verified: true`

- `GET /api/v1/driver/rides/available` (no verification required)
- `POST /api/v1/driver/rides/{id}/accept` ⚠️ **Requires verification**
- `POST /api/v1/driver/rides/{id}/start`
- `POST /api/v1/driver/rides/{id}/complete`

**Error if not verified:**
```json
{
  "detail": "Your account is pending admin verification. You cannot accept rides yet."
}
```

**Error if not driver:**
```json
{
  "detail": "Access denied. Driver role required."
}
```

---

### Admin Endpoints
**Requires:** `role: "admin"`

- `GET /api/v1/admin/dashboard/stats`
- `GET /api/v1/admin/users`
- `PUT /api/v1/admin/drivers/{id}/verify`
- `GET /api/v1/admin/analytics/revenue`

**Error if not admin:**
```json
{
  "detail": "Access denied. Admin role required."
}
```

---

## Testing Workflow

### Step 1: Create Admin Account
```bash
# Temporarily register admin (use signup/customer then manually change role in DB)
# Or create via MongoDB shell:

mongosh
use ride_aggregator

db.users.insertOne({
  phone: "+919999999999",
  name: "Admin User",
  role: "admin",
  password_hash: "$2b$12$...", # Use bcrypt to hash "admin123"
  is_active: true,
  is_verified: true,
  created_at: new Date()
})
```

**Or hash password in Python:**
```python
from passlib.context import CryptContext
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
print(pwd_context.hash("admin123"))
```

### Step 2: Register Customer
```bash
curl -X POST http://localhost:8000/api/v1/auth/signup/customer \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Test Customer",
    "phone": "+919876543210",
    "password": "customer123"
  }'
```

**Save the `access_token`**

### Step 3: Register Driver (Pending Verification)
```bash
curl -X POST http://localhost:8000/api/v1/auth/signup/driver \
  -F "name=Test Driver" \
  -F "phone=+919876543211" \
  -F "password=driver123" \
  -F "driving_license=DL1234567890" \
  -F "vehicle_number=MH02AB1234" \
  -F "vehicle_type=sedan" \
  -F "profile_photo=@test_photo.jpg"
```

**Save the `access_token` and `user.id`**

### Step 4: Driver Checks Status (Not Verified)
```bash
curl -X GET http://localhost:8000/api/v1/auth/verification-status \
  -H "Authorization: Bearer <driver_token>"
```

**Expected:** `is_verified: false`

### Step 5: Driver Tries to Accept Ride (Should Fail)
```bash
curl -X POST http://localhost:8000/api/v1/driver/rides/RIDE_ID/accept \
  -H "Authorization: Bearer <driver_token>"
```

**Expected Error (403):**
```json
{
  "detail": "Your account is pending admin verification. You cannot accept rides yet."
}
```

### Step 6: Admin Approves Driver
```bash
# First login as admin
curl -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"phone": "+919999999999", "password": "admin123"}'

# Approve driver
curl -X PUT "http://localhost:8000/api/v1/admin/drivers/DRIVER_ID/verify?is_verified=true" \
  -H "Authorization: Bearer <admin_token>"
```

### Step 7: Driver Checks Status (Now Verified)
```bash
curl -X GET http://localhost:8000/api/v1/auth/verification-status \
  -H "Authorization: Bearer <driver_token>"
```

**Expected:** `is_verified: true`

### Step 8: Driver Can Now Accept Rides ✅
```bash
curl -X POST http://localhost:8000/api/v1/driver/rides/RIDE_ID/accept \
  -H "Authorization: Bearer <driver_token>"
```

**Success!**

---

## Phone Number Format

**Valid formats:**
- `+919876543210` (with country code)
- `919876543210` (without +)
- `9876543210` (10 digits India)

**Regex pattern:** `^\+?[1-9]\d{9,14}$`

---

## File Upload Requirements

**Profile Photo:**
- **Allowed formats:** `.jpg`, `.jpeg`, `.png`, `.webp`
- **Max size:** Not enforced (add validation if needed)
- **Storage:** `uploads/profile_photos/`
- **Naming:** `<phone>_<timestamp>.ext`

**Example:**
```
uploads/profile_photos/+919876543211_1707561300.jpg
```

---

## Database Schema Changes

### users collection
```javascript
{
  _id: ObjectId,
  phone: "+919876543210",  // Changed from email
  name: "Bob Driver",
  role: "customer|driver|admin",
  password_hash: "$2b$12$...",
  is_active: true,
  is_verified: false,  // false for drivers until admin approves
  is_online: false,    // for drivers
  profile_picture: "uploads/profile_photos/...",
  driving_license: "DL1234567890",  // drivers only
  vehicle_id: ObjectId,  // drivers only
  rejection_reason: "...",  // if driver rejected
  verified_at: ISODate,  // when admin verified
  created_at: ISODate,
  last_login: ISODate
}
```

---

## Error Codes Summary

| Code | Error | Reason |
|------|-------|--------|
| 400 | Bad Request | Phone already registered, invalid input |
| 401 | Unauthorized | Invalid phone/password, token expired |
| 403 | Forbidden | Account deactivated, driver not verified |
| 404 | Not Found | User/driver not found |
| 500 | Internal Server Error | File upload failed |

---

## Security Notes

✅ **Passwords hashed** with bcrypt  
✅ **JWT tokens** with 30min access, 7 day refresh  
✅ **Role-based access** enforced at middleware level  
✅ **Phone uniqueness** validated  
✅ **File type validation** for uploads  
✅ **Driver verification** prevents unauthorized ride acceptance  

---

## Production Checklist

- [ ] Add file size limit for profile photos (e.g., 5MB)
- [ ] Store uploaded files in cloud storage (AWS S3, Azure Blob)
- [ ] Add image compression/resizing
- [ ] Implement refresh token rotation
- [ ] Add rate limiting for auth endpoints
- [ ] Send SMS OTP for phone verification
- [ ] Add email field (optional) for notifications
- [ ] Implement password reset via SMS
- [ ] Add 2FA for admin accounts
- [ ] Log all admin verification actions

---

**Ready to test! Start the server and follow the workflow above.** 🚀
