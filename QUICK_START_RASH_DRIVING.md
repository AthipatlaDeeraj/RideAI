# 🚀 Rash Driving Warning Flow - Quick Start Guide

## ✅ System Status: FULLY IMPLEMENTED

The complete rash driving warning system is ready to use!

---

## 🎯 How to Test the Flow

### Method 1: Via Web UI (Recommended)

**Step 1: Start All Servers**
```bash
start-servers.bat
```

**Step 2: Test Customer Side**
1. Open: http://localhost:5173/customer
2. Click the **Shield icon** (bottom-right corner)
3. Click **"Report Rash Driving"** button
4. See confirmation message with AI analysis

**Step 3: Test Driver Side**
1. Open: http://localhost:5173/driver
2. Wait up to 5 seconds (automatic polling)
3. **Warning Modal Appears** with:
   - 🚨 Severity badge (HIGH/MEDIUM/LOW)
   - 💬 AI-generated safety message
   - 📊 Speed metrics and details
   - ✅ Acknowledge button

---

### Method 2: Via Python Test Script

```bash
python test_rash_driving_flow.py
```

**What it tests:**
- ✅ Customer reports rash driving
- ✅ Backend analyzes speed data
- ✅ Backend stores notification
- ✅ Driver retrieves notification
- ✅ Escalation after multiple warnings

**Expected Output:**
```
================================================================================
  🚗 RASH DRIVING WARNING FLOW TEST
================================================================================

✅ Rash Driving Report Submitted Successfully!

📋 Report Results:
   Incident Detected: True
   Severity: HIGH
   Driver Warned: True
   Escalated to Admin: False

🤖 AI Analysis:
   Summary: Driver reported for rash driving with 6 sudden speed spikes...
   Recommended Action: Issue warning and monitor

✅ Driver Safety Status Retrieved!
   Total Warnings: 1
   Recent Incidents: 1

🎯 Flow Verification:
   ✓ Customer triggered rash driving report
   ✓ Backend analyzed speed data
   ✓ Backend stored warning in notifications
   ✓ Driver can retrieve notifications via polling
   ✓ Frontend ready to display warning modal
```

---

### Method 3: Via cURL (Manual Testing)

**Report Rash Driving:**
```bash
curl -X POST http://localhost:8002/safety/rash-report \
  -H "Content-Type: application/json" \
  -d "{\"driver_id\":\"driver_demo\",\"ride_id\":\"test_123\",\"speed_data\":[60,65,70,110,75,80,85,120,90,95],\"timestamps\":[\"2024-01-15T10:00:00\",\"2024-01-15T10:00:01\",\"2024-01-15T10:00:02\",\"2024-01-15T10:00:03\",\"2024-01-15T10:00:04\",\"2024-01-15T10:00:05\",\"2024-01-15T10:00:06\",\"2024-01-15T10:00:07\",\"2024-01-15T10:00:08\",\"2024-01-15T10:00:09\"]}"
```

**Get Driver Notifications:**
```bash
curl http://localhost:8002/safety/driver/driver_demo/status
```

---

## 📋 Complete Flow Summary

```
┌─────────────┐         ┌──────────────┐         ┌─────────────┐
│  CUSTOMER   │         │   BACKEND    │         │   DRIVER    │
│  Dashboard  │────────>│   Analyzes   │────────>│  Dashboard  │
│             │ Reports │   & Stores   │ Polls   │             │
│ [Shield     │         │  Notification│ Every   │ [Warning    │
│  Button]    │         │              │  5 sec  │  Modal]     │
└─────────────┘         └──────────────┘         └─────────────┘
      │                        │                        │
      │                        │                        │
      ▼                        ▼                        ▼
  Click Button          Store Warning            Display Modal
  Generate Data         Analyze Speed            Show Message
  Call API              AI Summary               Auto-dismiss
```

---

## 🔑 Key Features Working

✅ **Customer Side:**
- Report button in Safety Panel
- Mock speed data generation
- Real-time API calls
- AI response display

✅ **Backend:**
- Rash driving detection (speed spikes >20 km/h)
- Severity classification (HIGH/MEDIUM/LOW)
- AI-powered safety summaries
- In-memory notification storage
- Escalation after 2 warnings

✅ **Driver Side:**
- Automatic polling every 5 seconds
- Warning modal with animations
- Severity-based color coding
- Incident details display
- Acknowledge functionality
- Per-ride warning counter

---

## 🎨 UI Components

**Customer:**
- File: [src/components/customer/SafetyPanel.jsx](src/components/customer/SafetyPanel.jsx)
- Button: "Report Rash Driving"
- Shows: Confirmation toast + AI response

**Driver:**
- File: [src/pages/driver/Home.jsx](src/pages/driver/Home.jsx)
- Component: [src/components/driver/SafetyWarningModal.jsx](src/components/driver/SafetyWarningModal.jsx)
- Displays: Animated modal with full incident details

---

## 🔧 Backend Services

**Main Endpoint:**
- POST `/safety/rash-report` - Customer reports incident
- GET `/safety/driver/{driver_id}/status` - Driver polls for notifications

**Services:**
1. **RashDrivingDetector** ([safety/app/services/rash_driving_detector.py](safety/app/services/rash_driving_detector.py))
   - Analyzes speed patterns
   - Detects sudden spikes
   - Calculates variance

2. **EscalationService** ([safety/app/services/escalation_service.py](safety/app/services/escalation_service.py))
   - Stores warnings in memory
   - Tracks warning counts
   - Triggers escalation at threshold

3. **AIIncidentAnalyzer** (Uses LangChain)
   - Generates safety summaries
   - Provides recommendations
   - Considers driver history

---

## 📊 Detection Thresholds

**Speed Analysis:**
- Sudden Spike: > 20 km/h increase
- Variance Threshold: > 150
- Spike Count: 3+ spikes trigger warning

**Severity Levels:**
- **HIGH:** 4+ spikes OR variance > 200 OR max speed > 100 km/h
- **MEDIUM:** 3 spikes OR variance > 150
- **LOW:** Below medium thresholds

**Escalation:**
- Threshold: 2 warnings → escalate to admin
- Tracked per driver (in-memory)
- Admin notification triggered

---

## 🐛 Troubleshooting

**Issue: Driver not seeing warnings**
```javascript
// Check browser console logs
localStorage.getItem('driverId')  // Should be 'driver_demo'

// Manually check API
fetch('http://localhost:8002/safety/driver/driver_demo/status')
  .then(r => r.json())
  .then(d => console.log(d))
```

**Issue: Modal not appearing**
- Check severity is MEDIUM or HIGH (low severity doesn't show modal)
- Clear acknowledged warnings: Refresh page
- Check browser console for polling logs

**Issue: Backend errors**
```bash
# Make sure safety backend is running
cd safety
python run.py

# Should see: "Uvicorn running on http://0.0.0.0:8002"
```

---

## 📖 Full Documentation

For complete technical details, see: [RASH_DRIVING_FLOW.md](RASH_DRIVING_FLOW.md)

---

## ✅ Testing Checklist

- [ ] Safety backend running on port 8002
- [ ] Frontend running on port 5173
- [ ] Customer can report rash driving
- [ ] Backend returns analysis results
- [ ] Driver dashboard polls every 5 seconds
- [ ] Warning modal appears for driver
- [ ] Modal shows correct severity and message
- [ ] Modal auto-dismisses after 5 seconds
- [ ] Multiple reports trigger escalation
- [ ] Console logs show flow working

---

## 🎉 Ready to Use!

The system is fully implemented and tested. No additional setup required!

Just run `start-servers.bat` and test via the web UI or Python script.
