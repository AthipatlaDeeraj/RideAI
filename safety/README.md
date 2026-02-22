# Driver Safety Monitoring API

A complete FastAPI backend module for simulating and monitoring driver safety without real GPS or mobile sensors.

## 🎯 Features

- **Rash Driving Detection**: Analyzes speed patterns to detect unsafe driving
- **Phone Usage Detection**: Simulates computer vision to detect phone usage
- **Smart Escalation**: Automatic warning and escalation flow
- **Dummy Data Generation**: Realistic simulated data for testing
- **Clean API**: RESTful endpoints with OpenAPI documentation

---

## 🚀 Quick Start

### 1. Installation

```bash
# Install dependencies
pip install -r requirements.txt

# Or use the setup script (Windows)
setup.bat
```

### 2. Run the Server

```bash
python run.py
```

The server will start on **http://localhost:8002**

- **API Docs**: http://localhost:8002/docs
- **ReDoc**: http://localhost:8002/redoc

---

## 📁 Project Structure

```
safety/
├── app/
│   ├── __init__.py
│   ├── main.py                 # FastAPI application
│   ├── models.py               # Pydantic models
│   ├── routers/
│   │   ├── __init__.py
│   │   └── safety.py          # Safety API endpoints
│   └── services/
│       ├── __init__.py
│       ├── dummy_data_generator.py    # Generates test data
│       ├── rash_driving_detector.py   # Rash driving analysis
│       └── escalation_service.py      # Warning/escalation logic
├── requirements.txt
├── run.py
└── README.md
```

---

## 🔌 API Endpoints

### 1. Report Rash Driving

**POST** `/safety/rash-report`

Customer complaint triggers analysis of driver's speed data.

**Request:**
```json
{
  "driver_id": "DRV123",
  "customer_id": "CUST456",
  "complaint_text": "Driver was driving very fast",
  "ride_id": "RIDE789"
}
```

**Response:**
```json
{
  "incident_detected": true,
  "severity": "high",
  "driver_warned": true,
  "escalated": false,
  "details": {
    "analysis": {
      "sudden_spikes_count": 8,
      "acceleration_variance": 245.67,
      "average_speed_kmh": 72.5,
      "max_speed_kmh": 115.3
    },
    "detection_reason": "Excessive sudden speed changes (8 spikes detected); High acceleration variance (245.7)"
  },
  "timestamp": "2026-02-13T12:34:56.789Z"
}
```

### 2. Detect Phone Usage

**POST** `/safety/phone-usage`

Simulates computer vision analysis to detect phone usage.

**Request:**
```json
{
  "driver_id": "DRV123",
  "ride_id": "RIDE789",
  "duration_seconds": 60
}
```

**Response:**
```json
{
  "incident_detected": true,
  "severity": "medium",
  "driver_warned": true,
  "escalated": false,
  "details": {
    "monitoring_duration_seconds": 60,
    "total_samples": 30,
    "phone_detections": 12,
    "detection_rate": 40.0
  },
  "timestamp": "2026-02-13T12:35:00.000Z"
}
```

### 3. Get Driver Status

**GET** `/safety/driver/{driver_id}/status`

Returns current safety status for a driver.

**Response:**
```json
{
  "driver_id": "DRV123",
  "warnings": 2,
  "escalations": 0,
  "at_risk": true,
  "safety_score": 67.5,
  "total_incidents_history": 3,
  "last_incident_days_ago": 5
}
```

### 4. Reset Driver Warnings

**POST** `/safety/driver/{driver_id}/reset-warnings`

Admin action to reset warnings (useful after training).

**Response:**
```json
{
  "success": true,
  "message": "Reset warnings for driver DRV123",
  "previous_warnings": 2
}
```

---

## 🧠 How It Works

### Rash Driving Detection Algorithm

1. **Speed Data Analysis**
   - Calculates acceleration (speed changes over time)
   - Counts sudden speed spikes (> 20 km/h in 1 second)
   - Computes acceleration variance

2. **Severity Determination**
   - **HIGH**: 6+ sudden spikes OR variance > 300 OR max speed > 120 km/h
   - **MEDIUM**: 3+ sudden spikes OR variance > 150 OR max speed > 100 km/h
   - **LOW**: Normal driving with minor variations

3. **Metrics Tracked**
   - Sudden spikes count
   - Acceleration variance
   - Average speed
   - Maximum speed

### Escalation Flow

```
Customer Complaint
       ↓
Analyze Speed Data
       ↓
Rash Driving Detected?
       ↓
   YES → Warn Driver
       ↓
Too Many Warnings?
       ↓
   YES → Escalate to Admin
```

**Thresholds:**
- **Warning issued**: On medium/high severity incidents
- **Escalation**: After 2 warnings (high severity) or 3 warnings (medium severity)

### Phone Usage Detection

1. **Vision Simulation**
   - Samples taken every 2 seconds
   - Each sample has phone_detected flag and confidence score
   - Risky drivers have higher detection probability

2. **Severity Logic**
   - **HIGH**: Phone detected in > 50% of samples
   - **MEDIUM**: Phone detected in > 20% of samples
   - **LOW**: Minimal detections

---

## 🧪 Testing Examples

### Using curl

```bash
# Test rash driving report
curl -X POST "http://localhost:8002/safety/rash-report" \
  -H "Content-Type: application/json" \
  -d '{
    "driver_id": "DRV001",
    "customer_id": "CUST123",
    "complaint_text": "Very dangerous driving!"
  }'

# Test phone usage detection
curl -X POST "http://localhost:8002/safety/phone-usage" \
  -H "Content-Type: application/json" \
  -d '{
    "driver_id": "DRV001",
    "duration_seconds": 60
  }'

# Get driver status
curl "http://localhost:8002/safety/driver/DRV001/status"
```

### Using Python requests

```python
import requests

# Report rash driving
response = requests.post(
    "http://localhost:8002/safety/rash-report",
    json={
        "driver_id": "DRV001",
        "customer_id": "CUST123",
        "complaint_text": "Driver was speeding"
    }
)
print(response.json())
```

### Using Swagger UI

Open http://localhost:8002/docs and use the interactive API documentation to test endpoints.

---

## 🔧 Configuration

### Detection Thresholds

Edit [rash_driving_detector.py](app/services/rash_driving_detector.py):

```python
SUDDEN_SPIKE_THRESHOLD = 20.0  # km/h change threshold
HIGH_ACCELERATION_COUNT = 3    # Spikes before warning
ACCELERATION_VARIANCE_THRESHOLD = 150.0  # Variance threshold
```

### Escalation Settings

Edit [escalation_service.py](app/services/escalation_service.py):

```python
WARNING_THRESHOLD = 2  # Warnings before escalation
```

---

## 📊 Dummy Data Generation

The system generates realistic dummy data:

### Speed Profiles

- **Normal Driver**: Smooth speed variations (±5 km/h)
- **Rash Driver**: Sudden spikes every 20 seconds, high variance

### Driver Personas

Based on driver_id hash, generates:
- **Good Driver**: 0-2 warnings, safety score 85-100
- **Average Driver**: 2-5 warnings, safety score 60-85
- **Risky Driver**: 5-15 warnings, safety score 30-60

---

## 🏗️ Architecture

### Clean & Modular Design

- **Routers**: API endpoint definitions
- **Services**: Business logic (detection, escalation)
- **Models**: Pydantic schemas for validation
- **Async**: All operations are async-ready

### Scalability

- In-memory storage for demo (replace with Redis/DB for production)
- Async FastAPI for high concurrency
- Modular services can be microservices

---

## 🔮 Future Enhancements

- [ ] Real GPS data integration
- [ ] ML-based rash driving detection
- [ ] Real-time websocket notifications
- [ ] Dashboard for admin monitoring
- [ ] Driver training module integration
- [ ] SMS/Email notifications
- [ ] Persistent database storage

---

## 📝 License

MIT License - Free to use and modify

---

## 👨‍💻 Support

For issues or questions:
- Check API docs: http://localhost:8002/docs
- Review code comments in the modules
- Test using the interactive Swagger UI

---

**Built with FastAPI ❤️**
