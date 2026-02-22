# Ride Aggregator Backend API

Production-ready FastAPI backend for a ride aggregator platform (Uber-like) with MongoDB, JWT authentication, and role-based access control.

## 🚀 Features

- **FastAPI Framework**: High-performance async API
- **MongoDB**: NoSQL database with Motor (async driver)
- **JWT Authentication**: Secure token-based auth
- **Role-Based Access**: Customer, Driver, Admin roles
- **Real-Time Ride Flow**: Search → Accept → Start (OTP) → Complete
- **Dynamic Pricing**: Base fare + distance + time + surge multipliers
- **Geospatial Queries**: Find nearby drivers using MongoDB 2dsphere indexes
- **Driver Management**: Vehicle verification, document tracking
- **Admin Dashboard**: Analytics, user management, revenue reports
- **Production-Ready**: Environment config, logging, CORS, error handling

---

## 📁 Project Structure

```
backend/
├── app/
│   ├── main.py                 # FastAPI app entry point
│   ├── config.py               # Environment configuration
│   ├── database.py             # MongoDB connection & indexes
│   ├── schemas/                # Pydantic models
│   │   ├── auth.py
│   │   ├── ride.py
│   │   ├── vehicle.py
│   │   └── payment.py
│   ├── routers/                # API endpoints
│   │   ├── auth.py             # Register, Login
│   │   ├── customer.py         # Customer ride APIs
│   │   ├── driver.py           # Driver ride APIs
│   │   └── admin.py            # Admin management APIs
│   ├── services/               # Business logic
│   │   ├── ride_service.py
│   │   └── pricing_service.py
│   ├── middleware/
│   │   └── auth.py             # JWT verification
│   └── utils/
│       └── security.py         # Password hashing, JWT tokens
├── requirements.txt
├── .env.example
└── README.md
```

---

## 🛠️ Setup Instructions

### Prerequisites
- **Python 3.10+**
- **MongoDB 4.4+** (local or MongoDB Atlas)
- **pip** or **poetry**

### 1. Clone & Navigate
```bash
cd backend
```

### 2. Create Virtual Environment
```bash
python -m venv venv

# Windows
venv\Scripts\activate

# Linux/Mac
source venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Configure Environment
```bash
# Copy example env file
copy .env.example .env   # Windows
# or
cp .env.example .env     # Linux/Mac
```

**Edit `.env` file:**
```env
# MongoDB Connection
MONGODB_URL=mongodb://localhost:27017
# or use MongoDB Atlas
# MONGODB_URL=mongodb+srv://<username>:<password>@cluster.mongodb.net

# JWT Secret (Generate a strong secret key)
SECRET_KEY=your-super-secret-key-change-this-min-32-chars

# Frontend URL (for CORS)
FRONTEND_URL=http://localhost:5174
```

### 5. Start MongoDB (if local)
```bash
# Windows (MongoDB installed)
mongod

# Linux/Mac
sudo systemctl start mongod
# or
brew services start mongodb-community
```

### 6. Initialize Database (Optional - Creates Admin User)
```bash
python init_db.py
```

This creates:
- Admin user (Phone: +919999999999, Password: admin123)
- Required database indexes
- Uploads directory for profile photos

### 7. Run the Server
```bash
# Development mode with auto-reload
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# Or
python -m app.main
```

Server will start at: **http://localhost:8000**

### 8. Access API Documentation
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

---

## 🔐 Authentication System

### Phone-Based Login
The system uses **phone numbers** (not email) for authentication.

### User Roles
- **Customer**: Can request and rate rides (auto-verified)
- **Driver**: Can accept and complete rides (requires admin verification)
- **Admin**: Can manage users, verify drivers, view analytics

### Signup Endpoints

#### Customer Signup
**POST** `/api/v1/auth/signup/customer`
```json
{
  "name": "John Doe",
  "phone": "+919876543210",
  "password": "password123"
}
```
✅ Customers are **automatically verified** and can request rides immediately.

#### Driver Signup
**POST** `/api/v1/auth/signup/driver` (multipart/form-data)
- name
- phone
- password
- driving_license
- vehicle_number
- vehicle_type (sedan/suv/hatchback/auto/bike)
- profile_photo (image file)

⚠️ Drivers are in **"pending verification"** status until admin approves.

### Login
**POST** `/api/v1/auth/login`
```json
{
  "phone": "+919876543210",
  "password": "password123"
}
```

Response:
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer",
  "user": {
    "id": "65abc123...",
    "phone": "+919876543210",
    "name": "John Doe",
    "role": "customer",
    "is_verified": true
  }
}
```

### Authorization
All protected endpoints require JWT token:
```
Authorization: Bearer <your_jwt_token>
```

### Driver Verification Flow
1. Driver signs up → Status: `is_verified: false`
2. Driver cannot accept rides yet
3. Admin approves driver via `/api/v1/admin/drivers/{id}/verify`
4. Driver status → `is_verified: true`
5. Driver can now accept and complete rides ✅

📖 **Detailed auth testing guide:** [AUTH_TESTING.md](AUTH_TESTING.md)
```

---

## 📡 API Endpoints

### Authentication (`/api/v1/auth`)
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/register` | Register new user |
| POST | `/login` | Login with email/password |
| GET | `/me` | Get current user info |

### Customer (`/api/v1/customer`)
| Method | Endpoint | Description | Auth |
|--------|----------|-------------|------|
| POST | `/rides/estimate` | Get fare estimate | ✅ |
| POST | `/rides` | Create ride request | ✅ |
| GET | `/rides` | Get ride history | ✅ |
| GET | `/rides/{ride_id}` | Get ride details | ✅ |
| POST | `/rides/{ride_id}/cancel` | Cancel ride | ✅ |
| POST | `/rides/{ride_id}/rate` | Rate completed ride | ✅ |
| GET | `/profile` | Get customer profile | ✅ |

### Driver (`/api/v1/driver`)
| Method | Endpoint | Description | Auth |
|--------|----------|-------------|------|
| GET | `/rides/available` | Get nearby ride requests | ✅ |
| POST | `/rides/{ride_id}/accept` | Accept ride | ✅ |
| POST | `/rides/{ride_id}/start` | Start ride with OTP | ✅ |
| POST | `/rides/{ride_id}/complete` | Complete ride | ✅ |
| POST | `/rides/{ride_id}/cancel` | Cancel ride | ✅ |
| GET | `/rides` | Get ride history | ✅ |
| GET | `/earnings` | Get earnings summary | ✅ |
| POST | `/vehicles` | Add vehicle | ✅ |
| GET | `/vehicles` | Get vehicles | ✅ |
| POST | `/vehicles/{vehicle_id}/documents` | Upload document | ✅ |
| PUT | `/status` | Update online/offline status | ✅ |
| GET | `/profile` | Get driver profile | ✅ |

### Admin (`/api/v1/admin`)
| Method | Endpoint | Description | Auth |
|--------|----------|-------------|------|
| GET | `/dashboard/stats` | Real-time stats | ✅ Admin |
| GET | `/users` | Get all users | ✅ Admin |
| PUT | `/users/{user_id}/status` | Activate/deactivate user | ✅ Admin |
| GET | `/drivers/verification` | Get drivers pending verification | ✅ Admin |
| PUT | `/drivers/{driver_id}/vehicles/{vehicle_id}/verify` | Verify vehicle | ✅ Admin |
| GET | `/rides` | Get all rides | ✅ Admin |
| GET | `/analytics/revenue` | Revenue analytics | ✅ Admin |
| GET | `/pricing/rules` | Get pricing rules | ✅ Admin |

---

## 🎯 Ride Flow (Real Uber-Like Behavior)

### 1. Customer Requests Ride
```bash
POST /api/v1/customer/rides
{
  "pickup_location": {
    "address": "123 Main St",
    "latitude": 19.0760,
    "longitude": 72.8777
  },
  "dropoff_location": {
    "address": "456 Park Ave",
    "latitude": 19.1234,
    "longitude": 72.9876
  },
  "ride_type": "economy",
  "passenger_count": 2
}
```

**Response:** Ride created with status `searching`, OTP generated

### 2. Driver Sees Available Rides
```bash
GET /api/v1/driver/rides/available?latitude=19.0760&longitude=72.8777&radius_km=5
```

**Response:** List of nearby rides with customer pickup location

### 3. Driver Accepts Ride
```bash
POST /api/v1/driver/rides/{ride_id}/accept
```

**Response:** Ride status → `accepted`, driver assigned

### 4. Driver Arrives & Starts Ride with OTP
```bash
POST /api/v1/driver/rides/{ride_id}/start?otp=1234
```

**Response:** Ride status → `started` (OTP verified)

### 5. Driver Completes Ride
```bash
POST /api/v1/driver/rides/{ride_id}/complete
```

**Response:** Ride status → `completed`, payment processed

### 6. Customer Rates Ride
```bash
POST /api/v1/customer/rides/{ride_id}/rate
{
  "rating": 5,
  "feedback": "Great ride!"
}
```

---

## 💰 Pricing Calculation

**Formula:**
```python
Total Fare = (Base + Distance×Rate + Time×Rate) × Type × Surge
```

**Example:**
- Base Fare: ₹50
- Distance: 10 km × ₹12/km = ₹120
- Time: 25 min × ₹2/min = ₹50
- Ride Type: Economy (1.0×)
- Surge: Peak hour (1.5×)

**Total:** (50 + 120 + 50) × 1.0 × 1.5 = **₹330**

**Driver Earnings:** ₹330 - 20% commission = **₹264**

---

## 🗄️ MongoDB Collections

### users
```json
{
  "_id": ObjectId,
  "email": "string",
  "phone": "string",
  "name": "string",
  "role": "customer|driver|admin",
  "password_hash": "string",
  "is_active": true,
  "is_verified": false,
  "is_online": false,  // For drivers
  "rating": 4.8,
  "total_rides": 150,
  "created_at": ISODate,
  "last_login": ISODate
}
```

### rides
```json
{
  "_id": ObjectId,
  "customer_id": ObjectId,
  "driver_id": ObjectId,
  "pickup_location": {
    "address": "string",
    "coordinates": [lng, lat]  // GeoJSON for 2dsphere index
  },
  "dropoff_location": { /* same */ },
  "ride_type": "economy|premium|shared|luxury",
  "status": "searching|accepted|started|completed|cancelled",
  "distance_km": 10.5,
  "duration_minutes": 25,
  "fare": 330,
  "fare_details": { /* breakdown */ },
  "otp": "1234",
  "passenger_count": 2,
  "notes": "string",
  "rating_customer": 5,
  "feedback_customer": "string",
  "created_at": ISODate,
  "accepted_at": ISODate,
  "started_at": ISODate,
  "completed_at": ISODate
}
```

### vehicles
```json
{
  "_id": ObjectId,
  "driver_id": ObjectId,
  "vehicle_type": "sedan|suv|hatchback|auto|bike",
  "make": "Honda",
  "model": "City",
  "year": 2022,
  "color": "White",
  "registration_number": "MH02AB1234",
  "seating_capacity": 4,
  "is_verified": false,
  "documents": {
    "license": {
      "number": "string",
      "status": "pending|verified|rejected|expired",
      "expiry_date": ISODate
    },
    // rc, insurance, puc, permit
  },
  "created_at": ISODate
}
```

---

## 🧪 Testing with cURL

### Register & Login
```bash
# Register
curl -X POST http://localhost:8000/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{"email":"user@example.com","phone":"+919876543210","name":"John Doe","role":"customer","password":"password123"}'

# Login
curl -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"user@example.com","password":"password123"}'
```

### Create Ride (with token)
```bash
curl -X POST http://localhost:8000/api/v1/customer/rides \
  -H "Authorization: Bearer YOUR_TOKEN_HERE" \
  -H "Content-Type: application/json" \
  -d '{
    "pickup_location": {
      "address": "Downtown",
      "latitude": 19.0760,
      "longitude": 72.8777,
      "coordinates": [72.8777, 19.0760]
    },
    "dropoff_location": {
      "address": "Airport",
      "latitude": 19.0896,
      "longitude": 72.8656,
      "coordinates": [72.8656, 19.0896]
    },
    "ride_type": "economy",
    "passenger_count": 1
  }'
```

---

## 🔒 Security Features

✅ **Password Hashing**: bcrypt with salt  
✅ **JWT Tokens**: HS256 algorithm, expiry times  
✅ **Role-Based Auth**: Middleware for customer/driver/admin  
✅ **Input Validation**: Pydantic models with regex patterns  
✅ **CORS Protection**: Configured allowed origins  
✅ **MongoDB Injection Prevention**: ObjectId validation  

---

## 📊 Production Deployment

### Environment Variables
```env
DEBUG=False
ENVIRONMENT=production
SECRET_KEY=<strong-32-char-secret>
MONGODB_URL=mongodb+srv://...
FRONTEND_URL=https://yourdomain.com
```

### Docker Deployment
```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY ./app ./app
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

### MongoDB Atlas Setup
1. Create free cluster at https://cloud.mongodb.com
2. Add IP whitelist: `0.0.0.0/0` (or specific IPs)
3. Create database user
4. Get connection string
5. Update `MONGODB_URL` in `.env`

---

## 📈 Performance Optimizations

- **MongoDB Indexes**: Created on email, phone, role, status, coordinates (2dsphere)
- **Async Everywhere**: Motor driver, async/await throughout
- **Connection Pooling**: MongoDB connection reused across requests
- **Pagination**: Limit queries with skip/limit
- **Aggregation Pipelines**: For complex analytics queries

---

## 🐛 Troubleshooting

### MongoDB Connection Error
```
Error: Cannot connect to MongoDB
```
**Solution:** Ensure MongoDB is running and `MONGODB_URL` is correct

### JWT Token Invalid
```
401 Unauthorized: Invalid authentication credentials
```
**Solution:** Check token expiry, regenerate token via `/auth/login`

### CORS Error
```
Access-Control-Allow-Origin header is not present
```
**Solution:** Add frontend URL to `FRONTEND_URL` in `.env`

---

## 📄 License

MIT License - Free to use for learning and commercial projects

---

## 🤝 Contributing

1. Fork the repository
2. Create feature branch
3. Make changes
4. Submit pull request

---

## 📬 Contact

For questions or support, please open an issue on GitHub.

---

**Built with ❤️ using FastAPI, MongoDB, and modern Python async patterns**
