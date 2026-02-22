# Rash Driving Warning Flow - Implementation Guide

## 🎯 Overview
Complete implementation of the rash driving warning system where customers can report unsafe driving, and drivers receive real-time notifications.

## 📐 System Architecture

```
Customer Dashboard → Safety Panel → POST /safety/rash-report → Backend Analysis
                                                                      ↓
Driver Dashboard ← Polling (5s) ← GET /driver/{id}/status ← Notification Storage
```

## 🔄 Complete Flow

### 1️⃣ **Customer Reports Rash Driving**

**Location:** Customer Dashboard ([src/components/customer/SafetyPanel.jsx](src/components/customer/SafetyPanel.jsx))

```jsx
// Customer clicks "Report Rash Driving" button
const handleReportRashDriving = async () => {
  const speedData = safetyApi.generateMockSpeedData(true); // Simulated speed data
  const result = await safetyApi.reportRashDriving(driverId, rideId, speedData);
}
```

**API Call:** POST `http://localhost:8002/safety/rash-report`

```json
{
  "driver_id": "driver_demo",
  "ride_id": "ride_12345",
  "speed_data": [60, 65, 70, 110, 75, 80, ...], // 20 speed readings
  "timestamps": ["2024-01-15T10:30:00", ...]
}
```

---

### 2️⃣ **Backend Analyzes Speed Data**

**Location:** Safety Backend ([safety/app/routers/safety.py](safety/app/routers/safety.py))

```python
@router.post("/rash-report")
async def report_rash_driving(request: RashDrivingRequest):
    # Step 1: Analyze speed data
    detection_result = RashDrivingDetector.analyze_speed_data(
        request.speed_data,
        request.timestamps
    )
    
    # Step 2: Determine severity
    severity = RashDrivingDetector.determine_severity(
        detection_result['metrics']
    )
    
    # Step 3: Generate AI summary
    ai_summary = await AIIncidentAnalyzer.analyze_rash_driving(
        driver_history, detection_result
    )
    
    # Step 4: Process escalation
    driver_warned, escalated = await EscalationService.process_incident(
        driver_id=request.driver_id,
        severity=severity,
        incident_type="rash_driving",
        incident_data={...}
    )
```

**Detection Logic:** ([safety/app/services/rash_driving_detector.py](safety/app/services/rash_driving_detector.py))
- **Sudden Spike:** Speed increase > 20 km/h
- **Variance Threshold:** Variance > 150
- **Warning Trigger:** 3+ sudden spikes
- **Severity Levels:**
  - HIGH: 4+ spikes OR variance > 200 OR speed > 100 km/h
  - MEDIUM: 3 spikes OR variance > 150
  - LOW: Otherwise

---

### 3️⃣ **Backend Stores Warning Notification**

**Location:** Escalation Service ([safety/app/services/escalation_service.py](safety/app/services/escalation_service.py))

```python
class EscalationService:
    # In-memory storage
    driver_recent_incidents: Dict[str, list] = {}
    driver_warnings: Dict[str, int] = {}
    
    @staticmethod
    async def process_incident(driver_id, severity, incident_type, incident_data):
        # Store incident
        incident_record = {
            "timestamp": datetime.utcnow().isoformat(),
            "type": incident_type,
            "severity": severity.value,
            "warned": True,
            "escalated": escalated,
            "data": incident_data  # Contains AI summary, metrics
        }
        
        # Add to driver's incident list (keep last 10)
        driver_recent_incidents[driver_id].insert(0, incident_record)
        
        # Track warning count
        driver_warnings[driver_id] += 1
        
        # Escalate if threshold reached (2+ warnings)
        if driver_warnings[driver_id] >= WARNING_THRESHOLD:
            await _notify_admin(driver_id, incident_type, severity)
```

**Storage Structure:**
```python
driver_recent_incidents = {
    "driver_demo": [
        {
            "timestamp": "2024-01-15T10:30:45.123Z",
            "type": "rash_driving",
            "severity": "high",
            "warned": True,
            "escalated": False,
            "data": {
                "ride_id": "ride_12345",
                "metrics": {
                    "sudden_spikes_count": 4,
                    "max_speed_kmh": 110,
                    "average_speed_kmh": 75
                },
                "ai_summary": {
                    "summary": "Driver exhibited unsafe driving with 4 sudden speed changes...",
                    "recommended_action": "Immediate warning required..."
                }
            }
        }
    ]
}
```

---

### 4️⃣ **Driver Polls for Notifications**

**Location:** Driver Dashboard ([src/pages/driver/Home.jsx](src/pages/driver/Home.jsx))

```jsx
useEffect(() => {
  const driverId = localStorage.getItem('driverId') || 'driver_demo';
  
  const checkSafetyIncidents = async () => {
    const response = await fetch(
      `http://localhost:8002/safety/driver/${driverId}/status`
    );
    const safetyData = await response.json();
    
    // Check for new unacknowledged incidents
    if (safetyData.recent_incidents?.length > 0) {
      const latestIncident = safetyData.recent_incidents[0];
      const incidentId = latestIncident.timestamp;
      
      // Show modal for medium/high severity incidents not yet acknowledged
      if ((latestIncident.severity === 'medium' || latestIncident.severity === 'high')
          && !acknowledgedWarnings.has(incidentId)) {
        setSafetyWarning(latestIncident);
        setShowSafetyModal(true);
      }
    }
  };
  
  // Poll every 5 seconds
  const interval = setInterval(checkSafetyIncidents, 5000);
  checkSafetyIncidents(); // Initial check
  
  return () => clearInterval(interval);
}, [acknowledgedWarnings]);
```

**API Response:** GET `http://localhost:8002/safety/driver/{driver_id}/status`

```json
{
  "driver_id": "driver_demo",
  "total_warnings": 1,
  "escalation_count": 0,
  "status": "warned",
  "safety_score": 4.2,
  "recent_incidents": [
    {
      "timestamp": "2024-01-15T10:30:45.123Z",
      "type": "rash_driving",
      "severity": "high",
      "warned": true,
      "escalated": false,
      "data": {
        "ai_summary": {
          "summary": "Driver exhibited unsafe driving behavior...",
          "recommended_action": "Drive carefully and maintain steady speed"
        },
        "metrics": {
          "sudden_spikes_count": 4,
          "max_speed_kmh": 110
        }
      }
    }
  ]
}
```

---

### 5️⃣ **Driver Sees Warning Modal**

**Location:** Safety Warning Modal ([src/components/driver/SafetyWarningModal.jsx](src/components/driver/SafetyWarningModal.jsx))

**UI Elements:**
- 🚨 **Warning Icon** - Color-coded by severity (red/amber/blue)
- 📛 **Severity Badge** - HIGH/MEDIUM/LOW
- 📊 **Warning Counter** - "Warning #2 this ride"
- 💬 **AI Message** - Personalized safety message
- 📈 **Metrics** - Speed details, spike count
- ⏱️ **Auto-dismiss** - Closes after 5 seconds
- ✅ **Acknowledge Button** - Driver confirms reading

```jsx
<SafetyWarningModal
  isOpen={showSafetyModal}
  onClose={() => {
    setAcknowledgedWarnings(prev => new Set([...prev, safetyWarning.timestamp]));
    setShowSafetyModal(false);
  }}
  incident={safetyWarning}
  rideWarningCount={currentRideWarningCount}
/>
```

**Display Logic:**
- Shows only MEDIUM and HIGH severity incidents
- Tracks acknowledged warnings to prevent duplicates
- Counts warnings per ride for context
- Auto-dismisses to avoid blocking driver

---

## 🧪 Testing the Flow

### Quick Test via UI

1. **Start all servers:**
   ```bash
   start-servers.bat
   ```

2. **Open Customer Dashboard:**
   - Navigate to: http://localhost:5173/customer
   - Click the **Shield icon** (bottom-right) to open Safety Panel
   - Click **"Report Rash Driving"**
   - View confirmation and AI response

3. **Open Driver Dashboard:**
   - Navigate to: http://localhost:5173/driver
   - Wait up to 5 seconds for polling
   - **Warning modal appears** with incident details
   - Driver sees severity, message, and metrics

4. **Check Console Logs:**
   - Customer side: See POST request and response
   - Driver side: See polling logs and incident detection

---

### Test via Python Script

```bash
python test_rash_driving_flow.py
```

**What the script does:**
1. ✅ Generates realistic rash driving data (sudden speed spikes)
2. ✅ Sends POST request to `/safety/rash-report`
3. ✅ Displays backend analysis results
4. ✅ Retrieves driver notifications via GET `/driver/{id}/status`
5. ✅ Shows complete flow from customer → backend → driver
6. ✅ Tests escalation after multiple warnings

**Expected Output:**
```
================================================================================
  🚗 RASH DRIVING WARNING FLOW TEST
================================================================================

================================================================================
  STEP 1: Customer Reports Rash Driving
================================================================================

Driver ID: driver_demo
Ride ID: demo_ride_1234567890

📊 Generated Speed Data (20 points):
   Min Speed: 55 km/h
   Max Speed: 110 km/h
   Average Speed: 72.5 km/h
   Speed Spikes: [105, 108, 110]

📡 Sending POST request to: http://localhost:8002/safety/rash-report
📨 Response Status: 200

✅ Rash Driving Report Submitted Successfully!

📋 Report Results:
   Incident Detected: True
   Severity: HIGH
   Driver Warned: True
   Escalated to Admin: False

🤖 AI Analysis:
   Summary: Driver exhibited unsafe driving with 4 sudden speed changes...
   Recommended Action: Immediate warning required...

================================================================================
  STEP 2: Backend Stores Warning in Driver Notifications
================================================================================

⏳ Waiting 2 seconds for data to be stored...
✅ Warning stored in driver_recent_incidents

================================================================================
  STEP 3: Driver Polls for Safety Notifications
================================================================================

📡 Fetching driver safety status: GET /safety/driver/driver_demo/status

✅ Driver Safety Status Retrieved!

📊 Driver Status:
   Total Warnings: 1
   Escalation Count: 0
   Status: WARNED
   Safety Score: 4.2

🔔 Recent Incidents: 1

📋 Latest Incident Details:
   Timestamp: 2024-01-15T10:30:45.123456
   Type: rash_driving
   Severity: HIGH
   Driver Warned: True
   Escalated: False

🤖 Warning Message for Driver:
   Driver exhibited unsafe driving with 4 sudden speed changes...

================================================================================
  ✅ TEST COMPLETE
================================================================================
```

---

### Test via cURL

**1. Report Rash Driving:**
```bash
curl -X POST http://localhost:8002/safety/rash-report \
  -H "Content-Type: application/json" \
  -d '{
    "driver_id": "driver_demo",
    "ride_id": "test_ride_123",
    "speed_data": [60, 65, 70, 110, 75, 80, 85, 120, 90, 95, 70, 75, 80, 130, 85, 90, 75, 80, 85, 90],
    "timestamps": ["2024-01-15T10:30:00", "2024-01-15T10:30:01", "2024-01-15T10:30:02", "2024-01-15T10:30:03", "2024-01-15T10:30:04", "2024-01-15T10:30:05", "2024-01-15T10:30:06", "2024-01-15T10:30:07", "2024-01-15T10:30:08", "2024-01-15T10:30:09", "2024-01-15T10:30:10", "2024-01-15T10:30:11", "2024-01-15T10:30:12", "2024-01-15T10:30:13", "2024-01-15T10:30:14", "2024-01-15T10:30:15", "2024-01-15T10:30:16", "2024-01-15T10:30:17", "2024-01-15T10:30:18", "2024-01-15T10:30:19"]
  }'
```

**2. Get Driver Notifications:**
```bash
curl http://localhost:8002/safety/driver/driver_demo/status
```

---

## 📊 Data Flow Diagram

```
┌─────────────────────────────────────────────────────────────────────────┐
│                         RASH DRIVING WARNING FLOW                       │
└─────────────────────────────────────────────────────────────────────────┘

  CUSTOMER SIDE                BACKEND                    DRIVER SIDE
┌───────────────┐         ┌─────────────┐            ┌──────────────┐
│               │         │             │            │              │
│  SafetyPanel  │  POST   │  /rash-     │            │  Driver      │
│               ├────────>│  report     │            │  Dashboard   │
│  [Report Btn] │         │             │            │              │
│               │         │  1. Analyze │            │  [Polling    │
└───────────────┘         │     Speed   │            │   every 5s]  │
                          │  2. Detect  │            │              │
                          │     Severity│            └──────┬───────┘
                          │  3. AI      │                   │
                          │     Summary │                   │
                          │  4. Store   │                   │
                          │     Warning │                   │
                          │             │<──────────────────┘
                          │  Escalation │         GET
                          │  Service    │      /driver/{id}/status
                          │             │
                          │  ┌────────┐ │
                          │  │Incident│ │      Returns:
                          │  │Storage │ │      • recent_incidents[]
                          │  │In-     │ │      • warnings count
                          │  │Memory  │ │      • escalation status
                          │  └────────┘ │      • AI summary
                          └─────────────┘
                                ↓
                         ┌──────────────┐
                         │  driver_     │
                         │  recent_     │
                         │  incidents = │
                         │  {           │
                         │   "driver_   │
                         │    demo": [  │
                         │     {incident│
                         │      ...}    │
                         │   ]          │
                         │  }           │
                         └──────────────┘
```

---

## 🔑 Key Features

### ✅ **Implemented Features**

1. **Real-Time Detection**
   - Speed pattern analysis
   - Sudden spike detection (>20 km/h)
   - Variance calculation
   - Severity classification

2. **AI-Powered Analysis**
   - LangChain integration
   - Contextual safety summaries
   - Personalized recommendations
   - Driver history consideration

3. **Smart Escalation**
   - Warning threshold (2 warnings → escalation)
   - Per-driver tracking
   - Per-ride tracking
   - Admin notification on escalation

4. **Driver Notifications**
   - Automatic polling (5-second interval)
   - Severity filtering (medium/high only)
   - Duplicate prevention
   - Auto-dismiss after 5 seconds

5. **Rich UI**
   - Color-coded severity badges
   - Animated modals (Framer Motion)
   - Speed metrics display
   - Warning counter per ride
   - Acknowledge functionality

---

## 🎛️ Configuration

### Backend Thresholds

**File:** [safety/app/services/rash_driving_detector.py](safety/app/services/rash_driving_detector.py)

```python
SUDDEN_SPIKE_THRESHOLD = 20  # km/h increase to be considered a spike
VARIANCE_THRESHOLD = 150     # Speed variance threshold
SPIKE_COUNT_THRESHOLD = 3    # Number of spikes to trigger warning

# Severity Determination
if spike_count >= 4 or variance > 200 or max_speed > 100:
    return SeverityLevel.HIGH
elif spike_count >= 3 or variance > 150:
    return SeverityLevel.MEDIUM
else:
    return SeverityLevel.LOW
```

**File:** [safety/app/services/escalation_service.py](safety/app/services/escalation_service.py)

```python
WARNING_THRESHOLD = 2  # Warnings before escalation to admin
```

### Frontend Polling

**File:** [src/pages/driver/Home.jsx](src/pages/driver/Home.jsx)

```javascript
const POLLING_INTERVAL = 5000;  // 5 seconds
const AUTO_DISMISS_TIME = 5000; // Modal auto-dismiss after 5s
```

---

## 🔄 Future Enhancements

### Phase 1: Real Data Integration
- [ ] GPS speed tracking via device sensors
- [ ] Real-time WebSocket notifications
- [ ] Database persistence (MongoDB)

### Phase 2: Advanced Analytics
- [ ] ML-based pattern detection
- [ ] Historical trend analysis
- [ ] Predictive safety scoring

### Phase 3: Extended Features
- [ ] Driver training recommendations
- [ ] Safety achievement badges
- [ ] Insurance integration
- [ ] Regulatory compliance reports

---

## 🐛 Troubleshooting

### Issue: Driver not receiving notifications

**Check:**
1. Safety backend running on port 8002
2. Browser console shows polling requests every 5s
3. Driver ID matches between customer report and driver dashboard
4. Incident severity is MEDIUM or HIGH (LOW doesn't trigger modal)

**Fix:**
```javascript
// Check localStorage for driver ID
console.log(localStorage.getItem('driverId'));

// Manually check API
fetch('http://localhost:8002/safety/driver/driver_demo/status')
  .then(r => r.json())
  .then(d => console.log(d));
```

---

### Issue: Modal not appearing

**Check:**
1. Incident exists in backend response
2. Not already in `acknowledgedWarnings` set
3. Severity is medium or high
4. Modal component imported and rendered

**Fix:**
```javascript
// Clear acknowledged warnings
setAcknowledgedWarnings(new Set());

// Force modal display
setShowSafetyModal(true);
setSafetyWarning({
  severity: 'high',
  type: 'rash_driving',
  timestamp: Date.now(),
  data: { ai_summary: { summary: 'Test warning' } }
});
```

---

### Issue: Speed data not triggering detection

**Check:**
1. At least 3 sudden spikes (>20 km/h increase)
2. Speed variance > 150
3. 20 data points provided
4. Timestamps array matches speed_data length

**Fix:**
```javascript
// Generate guaranteed rash driving data
const speedData = [60, 65, 70, 110, 75, 80, 85, 120, 90, 95, 
                   70, 75, 80, 130, 85, 90, 75, 80, 85, 90];
// Contains 3 spikes: 110, 120, 130
```

---

## 📞 Support

For issues or questions:
1. Check browser console for error logs
2. Check backend terminal for request logs
3. Run `test_rash_driving_flow.py` to verify backend
4. Review this documentation for configuration

---

## ✅ Summary

The **Rash Driving Warning Flow** is fully implemented and tested:

✅ Customer can report rash driving via Safety Panel  
✅ Backend analyzes speed data and determines severity  
✅ AI generates personalized safety summaries  
✅ Warnings stored in in-memory notification system  
✅ Driver polls every 5 seconds for new incidents  
✅ Warning modal displays with full incident details  
✅ Escalation triggers after 2+ warnings  
✅ Complete end-to-end testing available  

The system is production-ready for in-memory operation and structured for easy upgrade to real-time WebSocket notifications and database persistence.
