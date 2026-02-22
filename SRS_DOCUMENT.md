# Software Requirements Specification (SRS)
## Ride Aggregator Platform

### Document Information
- **Project:** Ride Aggregator Platform
- **Version:** 1.0
- **Date:** February 12, 2026
- **Document Type:** Software Requirements Specification

---

## 1. Introduction

### 1.1 Purpose
This document specifies the functional and technical requirements for a comprehensive ride aggregator platform that connects customers seeking transportation with available drivers.

### 1.2 End Users

#### 1.2.1 Primary End Users:

**Customers (Passengers)**
- Individuals who need transportation services
- People who want to book rides from point A to point B
- Users who need various ride options (economy, premium, shared, electric vehicles)
- Travelers requiring scheduled or immediate transportation

**Drivers**
- Vehicle owners who want to provide transportation services
- Professional drivers looking for flexible income opportunities
- Individual entrepreneurs offering ride services
- Fleet operators managing multiple vehicles

**Administrators**
- Platform managers overseeing operations
- Customer support representatives
- System administrators managing users and settings
- Business analysts monitoring performance and safety

### 1.3 Why Are We Building This?

#### 1.3.1 Market Need
- **Urban Transportation Gap:** Growing demand for on-demand transportation in urban areas
- **Economic Opportunity:** Providing income opportunities for vehicle owners
- **Convenience:** Offering customers easy, reliable transportation options
- **Technology Integration:** Leveraging mobile and cloud technologies for seamless service

#### 1.3.2 Business Objectives
- Create a scalable ride-hailing platform
- Provide multiple ride options (auto-rickshaw, bike, car, premium, shared, electric)
- Ensure safe and secure transportation through OTP verification
- Enable real-time tracking and navigation
- Facilitate transparent pricing and multiple payment options
- Build a platform for sustainable transportation solutions

#### 1.3.3 Value Proposition
- **For Customers:** Convenient, safe, and affordable transportation
- **For Drivers:** Flexible earning opportunities with fair pricing
- **For Society:** Reduced traffic congestion through ride sharing
- **For Business:** Scalable platform with multiple revenue streams

---

## 2. Functional Requirements

### 2.1 User Registration System

#### 2.1.1 Customer Registration
**Requirement ID:** FR-001  
**Description:** The system shall allow individuals to register as customers to book rides.

**Registration Flow:**
1. Customer provides personal information (name, phone number)
2. Customer creates a secure password
3. System validates phone number format
4. System checks for duplicate phone numbers
5. Customer account is created and auto-verified
6. System generates authentication tokens
7. Customer gains access to ride booking features

**Acceptance Criteria:**
- Phone number must be unique in the system
- Password must be minimum 6 characters
- Name must be 2-100 characters
- Account is immediately active upon registration
- Customer receives access and refresh tokens

#### 2.1.2 Driver Registration
**Requirement ID:** FR-002  
**Description:** The system shall allow vehicle owners to register as drivers after verification.

**Registration Flow:**
1. Driver provides personal information (name, phone, password)
2. Driver uploads professional documents (driving license, vehicle registration)
3. Driver uploads profile photo
4. Driver provides vehicle details (type, registration number)
5. System validates all provided information
6. Admin reviews and approves driver application
7. Approved drivers can start accepting rides

**Acceptance Criteria:**
- All fields are mandatory for driver registration
- Profile photo must be in allowed formats (JPG, PNG, WEBP)
- Driving license and vehicle registration must be unique
- Vehicle types supported: sedan, suv, hatchback, auto, bike
- Driver status remains "pending verification" until admin approval
- Driver receives tokens only after admin approval

---

## 3. API Specifications

### 3.1 Authentication APIs

#### 3.1.1 Customer Signup API
**Endpoint:** `POST /auth/signup/customer`  
**Description:** Registers a new customer in the system

**Pydantic Model:**
```python
class CustomerSignup(UserBase):
    phone: str = Field(..., pattern=r'^\+?[1-9]\d{9,14}$')
    name: str = Field(..., min_length=2, max_length=100)
    password: str = Field(..., min_length=6)
```

**Response Model:**
```python
class Token(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    user: UserResponse
```

**Functionality:**
- Validates phone number format and uniqueness
- Hashes password securely
- Creates customer profile with role "customer"
- Generates JWT access and refresh tokens
- Returns authentication tokens and user information

#### 3.1.2 Driver Signup API
**Endpoint:** `POST /auth/signup/driver`  
**Description:** Registers a new driver with document verification

**Pydantic Model:**
```python
class DriverSignupData(BaseModel):
    name: str = Field(..., min_length=2, max_length=100)
    phone: str = Field(..., pattern=r'^\+?[1-9]\d{9,14}$')
    password: str = Field(..., min_length=6)
    driving_license: str = Field(..., min_length=5, max_length=50)
    vehicle_number: str = Field(..., min_length=5, max_length=20)
    vehicle_type: str = Field(..., pattern='^(sedan|suv|hatchback|auto|bike)$')
    # Plus file upload: profile_photo
```

**Functionality:**
- Validates all driver information and documents
- Saves uploaded profile photo securely
- Creates vehicle record in database
- Sets driver status to "pending verification"
- Links driver with their vehicle
- Requires admin approval before activation

#### 3.1.3 User Login API
**Endpoint:** `POST /auth/login`  
**Description:** Authenticates existing users (customers and drivers)

**Pydantic Model:**
```python
class UserLogin(BaseModel):
    phone: str = Field(..., pattern=r'^\+?[1-9]\d{9,14}$')
    password: str
```

**Functionality:**
- Validates credentials against database
- Verifies account is active and verified
- Generates new authentication tokens
- Returns user profile and tokens for session management

### 3.2 Ride Management APIs

#### 3.2.1 Create Ride Request API
**Endpoint:** `POST /api/v1/customer/rides/demo`  
**Description:** Allows customers to book a new ride

**Pydantic Model:**
```python
class RideRequest(BaseModel):
    pickup_location: Location
    dropoff_location: Location
    ride_type: RideType = RideType.ECONOMY
    scheduled_time: Optional[datetime] = None
    passenger_count: int = Field(1, ge=1, le=6)
    notes: Optional[str] = None

class Location(BaseModel):
    address: str
    latitude: float = Field(..., ge=-90, le=90)
    longitude: float = Field(..., ge=-180, le=180)
    coordinates: List[float]  # [longitude, latitude] for MongoDB GeoJSON
```

**Functionality:**
- Validates pickup and dropoff locations
- Calculates distance and estimated fare
- Creates ride request in database with status "searching_driver"
- Generates unique ride ID for tracking
- Returns ride details with estimated pricing

#### 3.2.2 Get Available Rides API
**Endpoint:** `GET /api/v1/driver/rides/available/demo`  
**Description:** Shows available ride requests to drivers

**Response Model:**
```python
class RideResponse(BaseModel):
    id: str
    customer_id: str
    driver_id: Optional[str] = None
    pickup_location: Location
    dropoff_location: Location
    ride_type: RideType
    status: RideStatus
    distance_km: Optional[float] = None
    duration_minutes: Optional[int] = None
    fare: Optional[float] = None
    otp: Optional[str] = None
    driver_info: Optional[dict] = None
    vehicle_info: Optional[dict] = None
    created_at: datetime
```

**Functionality:**
- Filters rides by status "searching_driver"
- Shows rides within driver's proximity
- Provides pickup/dropoff locations and estimated fare
- Allows drivers to see customer information
- Updates ride listings in real-time

#### 3.2.3 Accept Ride API
**Endpoint:** `POST /api/v1/driver/rides/{ride_id}/accept/demo`  
**Description:** Allows drivers to accept available ride requests

**Functionality:**
- Assigns driver to the specified ride
- Changes ride status from "searching_driver" to "driver_assigned"
- Generates 4-digit OTP for ride verification
- Updates ride with driver and vehicle information
- Notifies customer of driver assignment

#### 3.2.4 OTP Verification API
**Endpoint:** `POST /api/v1/driver/rides/{ride_id}/verify-otp`  
**Description:** Verifies customer-provided OTP before starting ride

**Pydantic Model:**
```python
class OTPVerification(BaseModel):
    otp: str = Field(..., pattern=r'^\d{4}$')
```

**Functionality:**
- Validates 4-digit OTP against stored value
- Confirms customer identity before ride start
- Updates ride status to "in_progress" upon successful verification
- Records ride start time
- Enables trip tracking and navigation

#### 3.2.5 Start Ride API
**Endpoint:** `PUT /api/v1/rides/{ride_id}/start`  
**Description:** Marks ride as started and begins tracking

**Functionality:**
- Changes ride status to "in_progress"
- Records actual start time
- Enables real-time location tracking
- Provides Google Maps navigation to driver
- Updates customer with ride progress

#### 3.2.6 Complete Ride API
**Endpoint:** `PUT /api/v1/rides/{ride_id}/complete`  
**Description:** Marks ride as completed and processes payment

**Functionality:**
- Changes ride status to "completed"
- Records completion time and final location
- Calculates final fare based on distance and time
- Processes payment if configured
- Enables customer and driver to rate the ride
- Updates driver earnings and customer ride history

### 3.3 User Profile APIs

#### 3.3.1 User Profile Response Model
```python
class UserResponse(BaseModel):
    id: str
    phone: str
    name: str
    role: str  # "customer", "driver", or "admin"
    is_active: bool
    is_verified: bool
    created_at: datetime
    profile_picture: Optional[str] = None
    rating: Optional[float] = None
    total_rides: int = 0
    
    # Driver-specific fields
    driving_license: Optional[str] = None
    vehicle_id: Optional[str] = None
```

---

## 4. User Interface Specifications

### 4.1 Navigation Structure

#### 4.1.1 Customer Interface Navigation

**Landing Page** (`/`)
- Entry point for new users
- Options to sign up as customer or driver
- Login for existing users

**Customer Authentication Flow:**
- **Sign Up** (`/signup-customer`) → Customer Registration Form → Dashboard
- **Login** (`/login`) → Authentication → Dashboard

**Customer Dashboard** (`/customer`)
- **Home** (`/customer/home`) - Main ride booking interface
- **Services** (`/customer/services`) - Available ride types (auto, car, bike, premium, shared, electric)
- **Ride Tracking** (`/customer/tracking`) - Real-time ride progress and driver location
- **History** (`/customer/history`) - Past ride records and receipts
- **Payments** (`/customer/payments`) - Payment methods and transaction history
- **Offers** (`/customer/offers`) - Promotional offers and discount codes
- **Support** (`/customer/support`) - Help center and customer service

#### 4.1.2 Driver Interface Navigation

**Driver Authentication Flow:**
- **Sign Up** (`/signup-driver`) → Driver Registration Form → Pending Verification → Dashboard

**Driver Dashboard** (`/driver`)
- **Home** (`/driver/home`) - Available rides, OTP verification, navigation
- **Earnings** (`/driver/earnings`) - Income tracking and payment details
- **History** (`/driver/history`) - Completed ride records
- **Vehicle Management** (`/driver/vehicle`) - Vehicle information and documents
- **Subscriptions** (`/driver/subscriptions`) - Premium features and subscriptions
- **Notifications** (`/driver/notifications`) - System alerts and updates

#### 4.1.3 Admin Interface Navigation

**Admin Dashboard** (`/admin`)
- **Overview** (`/admin/dashboard`) - System statistics and metrics
- **Live Monitor** (`/admin/monitor`) - Real-time ride tracking and operations
- **User Management** (`/admin/users`) - Customer account management
- **Driver Management** (`/admin/drivers`) - Driver verification and approval
- **Pricing Rules** (`/admin/pricing`) - Fare calculation and surge pricing
- **Support Tickets** (`/admin/support`) - Customer service management
- **Safety Incidents** (`/admin/safety`) - Safety reports and incident management
- **AI Observability** (`/admin/ai`) - AI system monitoring and analytics
- **Reports & Analytics** (`/admin/reports`) - Business intelligence and reporting
- **System Settings** (`/admin/settings`) - Platform configuration and settings

### 4.2 Key User Flows

#### 4.2.1 Customer Ride Booking Flow
1. **Customer Home** → Select pickup/dropoff locations
2. **Services Page** → Choose ride type (economy, premium, shared, etc.)
3. **Booking Confirmation** → Review fare estimate and confirm
4. **Driver Assignment** → Wait for driver acceptance and receive OTP
5. **OTP Verification** → Share OTP with driver to start ride
6. **Ride Tracking** → Monitor real-time location and ETA
7. **Ride Completion** → Rate driver and view final fare

#### 4.2.2 Driver Ride Fulfillment Flow
1. **Driver Home** → View available ride requests
2. **Ride Acceptance** → Accept ride and receive customer details
3. **Navigation** → Get directions to customer pickup location
4. **OTP Verification** → Verify customer OTP to start ride
5. **Trip Navigation** → Navigate to destination with real-time updates
6. **Ride Completion** → Mark ride complete and rate customer

#### 4.2.3 Admin Management Flow
1. **Admin Dashboard** → Monitor system overview
2. **Driver Management** → Review and approve driver applications
3. **Live Monitor** → Track active rides and system health
4. **User Management** → Handle customer accounts and issues
5. **Reports** → Generate business analytics and performance metrics

### 4.3 Mobile-Responsive Design
- All interfaces are optimized for mobile devices
- Touch-friendly navigation and controls
- Real-time map integration for location services
- Offline capability for essential functions
- Push notifications for ride updates

---

## 5. Technical Architecture

### 5.1 Frontend Technology Stack
- **Framework:** React.js with Vite build tool
- **Styling:** Tailwind CSS for responsive design
- **State Management:** Custom hooks and context
- **Maps Integration:** Google Maps for navigation and location services
- **Real-time Updates:** WebSocket connections for live data

### 5.2 Backend Technology Stack
- **Framework:** FastAPI (Python) for high-performance APIs
- **Database:** MongoDB for flexible document storage
- **Authentication:** JWT tokens for secure session management
- **File Storage:** Local filesystem for profile photos and documents
- **APIs:** RESTful architecture with Pydantic model validation

### 5.3 Security Features
- **OTP Verification:** 4-digit codes for ride start verification
- **Password Security:** Bcrypt hashing for user passwords
- **Token-based Authentication:** JWR access and refresh tokens
- **Input Validation:** Pydantic models for API request validation
- **CORS Configuration:** Secure cross-origin request handling

---

## 6. Integration Points

### 6.1 External Services
- **Google Maps API:** For navigation, geocoding, and real-time directions
- **Payment Gateways:** Integration-ready for various payment methods
- **SMS Service:** For OTP delivery and notifications
- **Push Notifications:** Real-time updates for riders and drivers

### 6.2 Database Schema

The application uses **MongoDB** as the primary database with the following collections and schema design:

#### 6.2.1 Database Structure
**Database Name:** `ride_aggregator`  
**Technology:** MongoDB (Document-based NoSQL)  
**Connection:** `mongodb://localhost:27017`

#### 6.2.2 Collection Schemas

##### **Users Collection**
Stores all user types (customers, drivers, administrators) in a single collection.

```json
{
  "_id": "ObjectId",
  "phone": "String (Unique, Index)", 
  "name": "String (2-100 chars)",
  "role": "String (Enum: customer|driver|admin, Index)",
  "password_hash": "String (bcrypt)",
  "is_active": "Boolean",
  "is_verified": "Boolean",
  "created_at": "DateTime",
  "updated_at": "DateTime",
  "total_rides": "Number (Default: 0)",
  "rating": "Number (Optional, 1-5 scale)",
  "profile_picture": "String (Optional, file path)",
  
  // Driver-specific fields
  "driving_license": "String (Optional, 5-50 chars)",
  "vehicle_id": "ObjectId (Optional, Reference to vehicles)",
  "is_online": "Boolean (Optional, for drivers)"
}
```

**Indexes:**
- `phone` (Unique)
- `role` 

##### **Rides Collection**
Manages the complete ride lifecycle from request to completion.

```json
{
  "_id": "ObjectId",
  "customer_id": "ObjectId (Index, Reference to users)",
  "driver_id": "ObjectId (Optional, Index, Reference to users)",
  "status": "String (Enum: searching_driver|driver_assigned|in_progress|completed|cancelled, Index)",
  "ride_type": "String (Enum: economy|premium|shared|luxury)",
  "passenger_count": "Number (1-6)",
  
  "pickup_location": {
    "address": "String",
    "latitude": "Number (-90 to 90)",
    "longitude": "Number (-180 to 180)",
    "coordinates": "[longitude, latitude] (GeoJSON, 2dsphere Index)"
  },
  
  "dropoff_location": {
    "address": "String", 
    "latitude": "Number (-90 to 90)",
    "longitude": "Number (-180 to 180)",
    "coordinates": "[longitude, latitude] (GeoJSON, 2dsphere Index)"
  },
  
  "distance_km": "Number (Optional)",
  "duration_minutes": "Number (Optional)",
  "fare": "Number (Optional)",
  "otp": "String (Optional, 4-digit verification code)",
  
  "driver_info": {
    "name": "String",
    "phone": "String",
    "rating": "Number",
    "vehicle_info": "Object"
  },
  
  "vehicle_info": {
    "vehicle_type": "String",
    "make": "String",
    "model": "String", 
    "registration_number": "String",
    "color": "String"
  },
  
  "scheduled_time": "DateTime (Optional)",
  "created_at": "DateTime (Index)",
  "started_at": "DateTime (Optional)",
  "completed_at": "DateTime (Optional)",
  "notes": "String (Optional)"
}
```

**Indexes:**
- `customer_id`
- `driver_id`
- `status`
- `created_at`
- `pickup_location.coordinates` (2dsphere)
- `dropoff_location.coordinates` (2dsphere)

##### **Vehicles Collection**
Stores driver vehicle information and verification status.

```json
{
  "_id": "ObjectId",
  "driver_id": "ObjectId (Index, Reference to users)",
  "vehicle_type": "String (Enum: sedan|suv|hatchback|auto|bike)",
  "make": "String",
  "model": "String",
  "year": "Number (2000-2026)",
  "color": "String", 
  "registration_number": "String (Unique, Index)",
  "seating_capacity": "Number (1-8)",
  "is_verified": "Boolean (Default: false)",
  
  "documents": {
    "license": {
      "type": "String",
      "number": "String",
      "status": "String (Enum: pending|verified|rejected|expired)",
      "expiry_date": "DateTime (Optional)",
      "verified_at": "DateTime (Optional)",
      "rejection_reason": "String (Optional)"
    },
    "registration": "Object (Same structure as license)",
    "insurance": "Object (Same structure as license)",
    "puc": "Object (Same structure as license)",
    "permit": "Object (Same structure as license)"
  },
  
  "created_at": "DateTime"
}
```

**Indexes:**
- `driver_id`
- `registration_number` (Unique)

##### **Payments Collection**
Tracks all payment transactions and statuses.

```json
{
  "_id": "ObjectId",
  "ride_id": "ObjectId (Index, Reference to rides)",
  "user_id": "ObjectId (Index, Reference to users)",
  "amount": "Number",
  "payment_method": "String (Enum: cash|card|upi|wallet)",
  "status": "String (Enum: pending|completed|failed|refunded, Index)",
  "transaction_id": "String (Optional, External payment gateway ID)",
  "created_at": "DateTime",
  "completed_at": "DateTime (Optional)"
}
```

**Indexes:**
- `ride_id`
- `user_id`
- `status`

##### **Notifications Collection**
Stores user notifications and system alerts.

```json
{
  "_id": "ObjectId",
  "user_id": "ObjectId (Index, Reference to users)",
  "title": "String",
  "message": "String",
  "type": "String (Enum: ride_update|payment|system|promotion)",
  "is_read": "Boolean (Default: false)",
  "data": "Object (Optional, additional notification data)",
  "created_at": "DateTime (Index)"
}
```

**Indexes:**
- `user_id`
- `created_at`

#### 6.2.3 Database Relationships

##### **User-Ride Relationships:**
- **Customer → Rides:** One-to-Many (customer_id in rides)
- **Driver → Rides:** One-to-Many (driver_id in rides)

##### **User-Vehicle Relationships:**
- **Driver → Vehicles:** One-to-Many (driver_id in vehicles)
- **User → Vehicle:** Referenced via vehicle_id in users collection

##### **Ride-Payment Relationships:**
- **Ride → Payment:** One-to-One (ride_id in payments)

##### **User-Notification Relationships:**
- **User → Notifications:** One-to-Many (user_id in notifications)

#### 6.2.4 Geospatial Features
- **Location Indexing:** 2dsphere indexes on pickup and dropoff coordinates
- **Proximity Queries:** Find nearby drivers using MongoDB's geospatial queries
- **Location Format:** GeoJSON coordinates [longitude, latitude]

#### 6.2.5 Data Validation
- **Pydantic Models:** Server-side validation using Pydantic schemas
- **Unique Constraints:** Phone numbers and vehicle registration numbers
- **Enumerated Values:** Strict validation for status, roles, and types
- **Range Validation:** Coordinates, ratings, and capacity limits

#### 6.2.6 Security Considerations
- **Password Storage:** bcrypt hashing for user passwords
- **PII Protection:** Sensitive data like phone numbers indexed but encrypted
- **Data Integrity:** Foreign key relationships maintained through application logic
- **Access Control:** Role-based access through JWT tokens


---

## 7. Performance Requirements

### 7.1 System Performance
- API response time: < 200ms for standard operations
- Real-time updates: < 2 seconds latency
- Concurrent users: Support for 1000+ simultaneous users
- Uptime: 99.9% availability requirement

### 7.2 Scalability
- Horizontal scaling capability for increased load
- Database indexing for efficient query performance
- Caching strategies for frequently accessed data
- Load balancing for high availability

---

## 8. Conclusion

This SRS document outlines a comprehensive ride aggregator platform that serves customers, drivers, and administrators with a full-featured transportation solution. The system provides secure registration, real-time ride management, OTP verification for safety, multiple vehicle options, and comprehensive management tools for all user types.

The platform is designed to scale efficiently while maintaining high performance and security standards, making it suitable for deployment in various urban transportation markets.