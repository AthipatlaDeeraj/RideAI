# 🔍 Safety Module Complete Walkthrough

## 📋 Overview
The safety module detects driver violations, issues warnings, and escalates repeat offenders to admins using AI-powered analysis.

---

## 🔄 Complete Flow (Step-by-Step)

### **When You Submit a Rash Driving Complaint:**

```
Customer Complaint → Speed Analysis → Detection → Warning System → AI Summary → Response
```

---

## 📍 STEP 1: API Receives Request

**File:** `app/routers/safety.py` (Line 19)

**What happens:**
- You POST to `/safety/rash-report` with:
  ```json
  {
    "driver_id": "DRV123",
    "customer_id": "CUST001", 
    "complaint_text": "Driver was speeding"
  }
  ```

**Code location:**
```python
@router.post("/rash-report", response_model=SafetyIncidentResponse)
async def report_rash_driving(request: RashReportRequest):
```

---

## 📍 STEP 2: Generate Speed Data

**File:** `app/routers/safety.py` (Line 37-45)

**What happens:**
1. System generates dummy speed data (simulates GPS tracking)
2. Checks driver's safety score from history
3. If safety score < 70, generates "risky" speed profile with more spikes

**Code:**
```python
driver_history = DummyDataGenerator.get_driver_history(request.driver_id)
is_risky_driver = driver_history["safety_score"] < 70

speed_data = DummyDataGenerator.generate_speed_profile(
    duration_seconds=300,  # 5 minutes of data
    base_speed=60.0,
    is_rash=is_risky_driver  # More spikes if risky driver
)
```

**Example speed data:**
```python
[
  {"timestamp": 0.0, "speed_kmh": 60.0},
  {"timestamp": 1.0, "speed_kmh": 85.0},  # +25 km/h spike!
  {"timestamp": 2.0, "speed_kmh": 65.0},
  ...
]
```

---

## 📍 STEP 3: Analyze Speed for Violations

**File:** `app/services/rash_driving_detector.py` (Line 18)

**What happens:**
1. Calculates acceleration between each speed point
2. Counts "sudden spikes" (speed changes > 20 km/h)
3. Calculates variance (how erratic the driving is)

**Detection Logic:**
```python
SUDDEN_SPIKE_THRESHOLD = 20.0  # km/h

# Loop through speed data
for i in range(1, len(speed_data)):
    acceleration = abs(current_speed - prev_speed)
    
    if acceleration > 20.0:
        sudden_spikes += 1  # Count the violation!
```

**Severity Determination (Line 89):**
```python
# HIGH severity
if sudden_spikes >= 6 or max_speed > 120:
    return SeverityLevel.HIGH, True

# MEDIUM severity  
elif sudden_spikes >= 3 or variance > 150:
    return SeverityLevel.MEDIUM, True

# LOW severity (safe)
else:
    return SeverityLevel.LOW, False
```

**Example Result:**
```python
{
  "rash_driving_detected": True,
  "severity": "high",
  "metrics": {
    "sudden_spikes_count": 7,  # ⚠️ Violation detected!
    "acceleration_variance": 245.67,
    "average_speed_kmh": 75.3,
    "max_speed_kmh": 125.0
  }
}
```

---

## 📍 STEP 4: Warning & Escalation System

**File:** `app/services/escalation_service.py` (Line 19)

**What happens:**

### 4A. Initialize Driver's Warning Count
```python
# First time seeing this driver?
if driver_id not in driver_warnings:
    driver_warnings[driver_id] = driver_history["total_warnings"]  # Start from history
```

### 4B. Process Based on Severity

```python
WARNING_THRESHOLD = 2  # Magic number!

if severity == HIGH:
    driver_warned = True
    driver_warnings[driver_id] += 1  # Increment count
    
    # Check escalation condition
    if driver_warnings[driver_id] >= 2:  # Hit threshold!
        escalated = True
        _notify_admin(driver_id)  # 🚨 ESCALATE!
    else:
        _warn_driver(driver_id)  # ⚠️ WARNING!
```

### 4C. The Counter in Action

**Example for driver "DRV123":**

| Violation # | Warnings Count | Action |
|-------------|----------------|--------|
| **1st** | 0 → 1 | ⚠️ WARNING: 1/2 |
| **2nd** | 1 → 2 | ⚠️ WARNING: 2/2 |
| **3rd** | 2 → 3 | 🚨 ESCALATED! (≥2) |

### 4D. Console Output

**File:** `app/services/escalation_service.py` (Line 87-108)

```python
async def _warn_driver(driver_id, incident_type, severity):
    count = driver_warnings[driver_id]
    print(f"⚠️  WARNING: Driver {driver_id}")
    print(f"   Incident: {incident_type} ({severity})")
    print(f"   Warning {count}/{WARNING_THRESHOLD}")

async def _notify_admin(driver_id, incident_type, severity):
    count = driver_warnings[driver_id]
    print(f"🚨 ESCALATED TO ADMIN")
    print(f"   Driver: {driver_id}")
    print(f"   Total Incidents: {count}")
    print(f"   Type: {incident_type} ({severity})")
```

**This is what you see in terminal!**

---

## 📍 STEP 5: AI Analysis (Grok)

**File:** `app/services/ai_incident_analyzer.py` (Line 66)

**What happens:**
1. Builds a detailed prompt with all context
2. Sends to Azure OpenAI (Grok-3-mini)
3. Gets AI-generated summary

**Prompt sent to Grok:**
```
Analyze this driver safety incident:

INCIDENT TYPE: Rash Driving

CUSTOMER COMPLAINT:
Driver was speeding and making sudden lane changes

TECHNICAL ANALYSIS:
- Sudden speed spikes: 7
- Acceleration variance: 245.67
- Average speed: 75.3 km/h
- Maximum speed: 125.0 km/h

DRIVER HISTORY:
- Safety Score: 55.0/100
- Previous Warnings: 1
- Escalated: Yes

Provide JSON format response.
```

**AI Response:**
```json
{
  "summary": "Driver exhibited dangerous behavior with 7 sudden speed changes and excessive speeding up to 125 km/h. Combined with low safety score, this represents a serious risk.",
  "severity": "high",
  "recommended_action": "Immediate suspension required",
  "risk_factors": ["Excessive speeding", "Multiple sudden speed changes", "Low safety score"]
}
```

---

## 📍 STEP 6: Build Final Response

**File:** `app/routers/safety.py` (Line 76-86)

**What you get back:**
```json
{
  "incident_detected": true,
  "severity": "high",
  "driver_warned": true,
  "escalated": true,  // ← 3rd violation triggers this!
  "details": {
    "complaint_text": "Driver was speeding",
    "analysis": {
      "sudden_spikes_count": 7,
      "max_speed_kmh": 125.0
    },
    "current_warnings": 3  // ← The counter value
  },
  "ai_summary": {
    "summary": "Driver exhibited dangerous behavior...",
    "severity": "high",
    "recommended_action": "Immediate suspension required",
    "risk_factors": ["Excessive speeding", "..."]
  },
  "timestamp": "2026-02-13T06:36:11.123Z"
}
```

---

## 🔍 How to Debug

### Check Warning Counter
**Swagger UI:**
```
GET /safety/driver/DRV123/status
```

**Response:**
```json
{
  "driver_id": "DRV123",
  "total_warnings": 3,
  "escalation_count": 1,
  "status": "escalated"
}
```

### Check Terminal Output
Look for these lines after each violation:
```
⚠️  WARNING: Driver DRV123 - Warning 1/2
⚠️  WARNING: Driver DRV123 - Warning 2/2
🚨 ESCALATED TO ADMIN: Driver DRV123 (3 incidents)
```

### Reset and Test Again
**Swagger UI:**
```
POST /safety/driver/DRV123/reset
```

This sets warnings back to 0.

---

## 🎯 Key Numbers to Remember

| Threshold | Value | Meaning |
|-----------|-------|---------|
| **WARNING_THRESHOLD** | 2 | Warnings before escalation |
| **SUDDEN_SPIKE_THRESHOLD** | 20 km/h | Speed change = violation |
| **HIGH_ACCELERATION_COUNT** | 3 spikes | Triggers detection |
| **Safety Score < 70** | Risky driver | Generates worse speed data |

---

## 🗂️ File Structure

```
safety/
├── app/
│   ├── routers/
│   │   └── safety.py          ← API endpoints (STEP 1)
│   ├── services/
│   │   ├── rash_driving_detector.py  ← Speed analysis (STEP 3)
│   │   ├── escalation_service.py     ← Warning counter (STEP 4)
│   │   ├── ai_incident_analyzer.py   ← AI summary (STEP 5)
│   │   └── dummy_data_generator.py   ← Speed data (STEP 2)
│   └── models.py              ← Request/Response schemas
```

---

## 💡 Quick Test

1. **First violation** → Check response: `"driver_warned": true, "escalated": false`
2. **Second violation** → Check response: `"driver_warned": true, "escalated": false`
3. **Third violation** → Check response: `"driver_warned": true, "escalated": true` ✅

**Terminal shows:** `🚨 ESCALATED TO ADMIN`

That's the trigger!
