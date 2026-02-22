# Driver Dashboard - Feature Documentation

## Overview
The driver dashboard provides complete ride management, earnings tracking, vehicle management, and subscription features with 6 main pages and mobile-responsive design.

---

## Pages

### 1. Home (`/driver`)
**Purpose:** Main control center for accepting rides and managing active trips

**Features:**
- 🔴 **Go Online/Offline Toggle:** Animated toggle switch to control availability
  - Online: Green indicator, accepting ride requests
  - Offline: Gray indicator, no requests received
  
- 📋 **Incoming Ride Requests:** List of pending ride requests with:
  - Customer name, rating, and avatar initials
  - Pickup and destination addresses with route visualization
  - Distance, estimated time, and fare amount
  - Surge multiplier badge (1.2x, 1.5x, etc.) when applicable
  - Accept/Reject buttons with icons
  - Auto-removal from list when accepted/rejected
  - Animated entrance/exit with Framer Motion

- 🚗 **Active Ride Card:** When a ride is accepted, displays:
  - Customer details with phone button
  - Pickup → Destination route with blue/red dots
  - Distance, ETA, and fare breakdown
  - **Start Trip** button → Opens OTP modal
  - **Navigate** button → Opens Google Maps with destination
  - **Collect Payment** button → Shows QR code for payment

- 🔢 **OTP Start Trip Flow:**
  - Modal with 4-digit OTP input field
  - Large centered text input with validation
  - Prevents trip start without valid 4-digit OTP
  - Customer provides OTP to verify ride start

- 💳 **QR Payment Screen:**
  - Large QR code placeholder (ready for UPI integration)
  - Trip fare displayed prominently
  - UPI ID and Trip ID shown below QR
  - "Payment Received" confirmation button

- 📍 **Navigation Redirect:**
  - Opens Google Maps in new tab with destination pre-filled
  - Uses Google Maps Directions API URL format
  - Compatible with mobile and desktop browsers

**Components Used:** Card, Button, Modal, Input, Power, MapPin, Navigation, QrCode icons

---

### 2. Earnings (`/driver/earnings`)
**Purpose:** Comprehensive earnings analytics with charts and statistics

**Features:**
- 📊 **Timeframe Toggle:** Switch between Daily and Monthly views

- 📈 **Stats Overview Cards:**
  - Today's/This Month's Earnings with trend percentage
  - Total Rides count
  - Distance covered (km) with trend
  - Average Rating (4.8 stars)

- 📉 **Interactive Earnings Chart:**
  - Daily: Last 7 days bar chart (Mon-Sun)
  - Monthly: Last 6 months bar chart (Sep-Feb)
  - Animated gradient bars (green)
  - Hover to show exact amount
  - Responsive height adjustment based on max value

- 💰 **Detailed Stats Breakdown:**
  - Total Hours/Days worked
  - Distance covered
  - Average per Ride
  - Average per KM
  - Average per Hour (daily only)
  - Performance comparison card with percentage increase

- ⭐ **Rating Breakdown:**
  - Large 4.8 rating display with stars
  - 5-star rating distribution with animated progress bars
  - Count for each star level (5★: 280, 4★: 45, etc.)
  - Percentage visualization
  - Performance insights card

- 💡 **Earnings Tips Card:**
  - Peak hours information (1.5-2x surge)
  - Rating requirements for premium rides
  - Monthly ride milestones for bonuses

**Animations:** Staggered bar chart animation, progress bar width transitions

---

### 3. Vehicle Management (`/driver/vehicle`)
**Purpose:** Manage multiple vehicles and document verification

**Features:**
- ⚠️ **Warning Banner:**
  - Appears when documents are expired/expiring
  - Shows count of documents needing attention
  - Yellow background with alert icon

- 🚗 **Active Vehicle Display:**
  - Large gradient card showing current vehicle
  - Vehicle name, number plate, type, year, color
  - "Active" status badge (green)
  - Quick vehicle details

- 🔄 **Vehicle List:**
  - All registered vehicles in scrollable list
  - Click to select/switch vehicle
  - Visual indication of selected vehicle (blue border)
  - "Switch" button for inactive vehicles
  - Icon changes based on selection

- 📄 **Documents Status Section:** 5 document types tracked:
  1. **Driving License** - Personal driving credential
  2. **Vehicle Registration (RC)** - Ownership document
  3. **Vehicle Insurance** - Coverage certificate
  4. **Pollution Certificate (PUC)** - Emission test
  5. **Commercial Permit** - Business authorization

- 🎨 **Status Color Coding:**
  - ✅ **Verified** (Green): Document approved and active
  - ⏰ **Expiring** (Yellow): Less than 30 days to expiration
  - ❌ **Expired** (Red): Past expiration date
  - ℹ️ **Pending** (Blue): Under review/verification

- 📤 **Document Upload:**
  - Upload/Re-upload button for each document
  - Expiry date display with calendar icon
  - Upload date timestamp
  - Verification checkmark for approved docs

- ➕ **Add Vehicle Modal:**
  - Form to register new vehicle
  - Fields: Name, Number, Year, Color, Type dropdown
  - Validation and submission

**Note:** Clear photos/scans required for faster verification (24-48 hours)

---

### 4. Subscriptions (`/driver/subscriptions`)
**Purpose:** Reduce platform commission through premium subscription plans

**Features:**
- 👑 **4 Subscription Plans:**

  **FREE Plan** (Gray)
  - ₹0/month
  - **20% commission**
  - Standard support
  - Basic ride requests
  - ❌ No priority or surge bonus

  **SILVER Plan** (Blue)
  - ₹499/month
  - **15% commission** (saves ₹925/month on ₹28.5k earnings)
  - Priority support
  - Priority ride requests
  - 1.2x surge bonus
  - ❌ No premium support or analytics

  **GOLD Plan** (Yellow) 🔥 **MOST POPULAR**
  - ₹899/month
  - **10% commission** (saves ₹1,951/month)
  - Premium 24/7 support
  - Priority ride requests
  - 1.5x surge bonus
  - Advanced analytics
  - Free vehicle insurance

  **PLATINUM Plan** (Purple)
  - ₹1,499/month
  - **Only 5% commission** (saves ₹2,751/month)
  - Dedicated support manager
  - First access to premium rides
  - 2x surge bonus
  - Advanced insights
  - Free vehicle + health insurance

- 💰 **Savings Calculator:**
  - Shows potential monthly savings for each plan
  - Green highlight for savings amount
  - Calculated based on average ₹28,500 monthly earnings

- 📊 **Current Plan Info:**
  - Displays active subscription
  - Commission percentage
  - Potential savings with upgrade

- ✅ **Feature Comparison:**
  - Check/X marks for each feature
  - Color-coded by plan tier
  - Easy visual comparison

- 🎁 **Benefits Section:**
  - Earn More: Lower commission explanation
  - Priority Access: Premium ride preference
  - Extra Bonuses: Surge multipliers

- ❓ **FAQ Section:**
  - Cancellation policy
  - Commission calculation
  - Payment methods

**Note:** Subscriptions auto-renew monthly and can be cancelled anytime

---

### 5. History (`/driver/history`)
**Purpose:** View past rides with detailed breakdown and customer feedback

**Features:**
- 📊 **Stats Overview Cards:**
  - Total Rides completed (last 30 days)
  - Total Earnings (₹ with tips)
  - Average Rating (stars)
  - Total Distance (km)

- 🔍 **Filters:**
  - **All Rides** - Complete history
  - **Completed** - Successfully finished trips
  - **Cancelled** - Rejected/failed rides

- 📅 **Last 30 Days Display:**
  - Chronological list of all rides
  - Most recent at top
  - Animated entrance with stagger effect

- 🎫 **Ride Cards:** Each ride shows:
  - Customer avatar with initials
  - Customer name and rating
  - Pickup → Destination with route dots
  - Date, time, distance, duration
  - Fare amount + tip (if any)
  - Status badge (Completed/Cancelled)

- 📖 **Expandable Details:** Click to reveal:
  - ⭐ **Your Rating:** 5-star display showing customer's rating
  - 💬 **Customer Feedback:** Written review/comments
  - 💵 **Fare Breakdown:** 
    - Base fare (60%)
    - Distance charge (40%)
  - Hover states and smooth expansion animation

- 🔴 **Cancelled Rides:**
  - Red background tint
  - "Cancelled" status badge
  - Reason for cancellation shown
  - Zero fare and duration

**Animations:** Card entrance stagger, expansion/collapse transitions

---

### 6. Notifications (`/driver/notifications`)
**Purpose:** Receive platform updates and AI-powered support assistance

**Features:**

#### **Notifications Tab** 🔔
- 📬 **Recent Notifications List:**
  - Earnings credited alerts (green)
  - Document expiration warnings (yellow)
  - New features/updates (blue)
  - Rating received notifications (green)
  - Promotional offers (purple)

- 🔴 **Unread Indicators:**
  - Blue left border for unread items
  - Blue dot badge on notification
  - Light blue background tint

- 🎨 **Color-Coded Icons:**
  - ✅ CheckCircle (green) - Positive events
  - ⚠️ AlertCircle (yellow/red) - Warnings
  - ℹ️ Info (blue/purple) - Informational

- ⏰ **Timestamps:** Relative time (2 hours ago, 1 day ago)

- ✓ **Mark All as Read:** Button to clear unread status

#### **AI Support Tab** 🤖
- 📞 **Contact Options Grid:**
  1. 💬 **Live Chat** - Available 24/7
  2. ☎️ **Call Support** - 1800-123-4567
  3. 📧 **Email** - driver-support@rideapp.com

- 🤖 **AI Chat Interface:**
  - Gradient header (blue-to-purple) with bot icon
  - Real-time message bubbles
  - Bot (blue) and User (gray) message differentiation
  - Auto-scroll to latest message
  - 400px height scrollable chat window

- 💡 **Quick Questions:** Pre-filled prompts:
  - "How do I increase my earnings?"
  - "Document verification status?"
  - "How to handle cancellations?"
  - "Subscription plans comparison"

- 🗨️ **Intelligent Bot Responses:**
  - Earnings advice → Subscription comparison
  - Documents → Verification timeline
  - Cancellations → Policy explanation
  - Subscriptions → Plan details
  - Fallback → Directs to human support

- 📚 **FAQ Accordion:**
  - "How do I get more ride requests?"
  - "What happens if I cancel a ride?"
  - "How long does document verification take?"

- 📝 **Message Input:**
  - Text field with send button
  - Enter key support for quick sending
  - Input clear after send

**Bot Integration Ready For:** OpenAI GPT-4, Google Dialogflow, Azure Bot Service

---

## Routing Structure

```
/driver
  ├── /                  → Home (Accept/Reject Rides)
  ├── /earnings         → Earnings Analytics
  ├── /vehicle          → Vehicle & Documents
  ├── /subscriptions    → Subscription Plans
  ├── /history          → Ride History
  ├── /notifications    → Notifications & AI Support
  └── /profile          → Driver Profile (TBD)
```

---

## Sidebar Navigation (Desktop)
**Visible:** Desktop only (≥768px)
**Items:**
1. 🏠 Home
2. 💰 Earnings
3. 🚗 Vehicle
4. 👑 Subscriptions
5. ⏱️ History
6. 🔔 Notifications
7. 👤 Profile (placeholder)

---

## Pending Integrations

### Third-Party APIs:
1. **Maps:** Google Maps Directions API for navigation
2. **UPI QR:** Generate dynamic UPI QR codes for payment collection
3. **AI Chat:** OpenAI/Dialogflow for intelligent support responses
4. **Real-time Updates:** WebSocket for live ride requests
5. **Payment Gateway:** Razorpay/Stripe for subscription payments

### Backend APIs:
- `GET /api/rides/requests` - Fetch incoming ride requests
- `POST /api/rides/:id/accept` - Accept ride request
- `POST /api/rides/:id/reject` - Reject ride request
- `POST /api/rides/:id/start` - Start trip with OTP verification
- `POST /api/rides/:id/complete` - Complete ride
- `GET /api/earnings` - Fetch earnings data
- `GET /api/vehicles` - List driver vehicles
- `POST /api/vehicles` - Add new vehicle
- `GET /api/documents` - Document verification status
- `POST /api/documents/upload` - Upload document
- `GET /api/subscriptions` - Available plans
- `POST /api/subscriptions/subscribe` - Subscribe to plan
- `GET /api/notifications` - Fetch notifications
- `POST /api/support/chat` - Send support message

---

## Tech Stack
- **React 19.2.0** - Component library
- **React Router 7.13.0** - Client-side routing
- **Framer Motion 12.34.0** - Animations & transitions
- **Lucide React 0.563.0** - Icon library
- **Tailwind CSS 3.4.19** - Utility-first styling
- **Zustand 5.0.11** - State management

---

## Key Design Patterns

### Color Coding for Status:
- 🟢 **Green** - Success, verified, active, earnings
- 🔵 **Blue** - Info, primary actions, active state
- 🟡 **Yellow** - Warning, expiring, pending
- 🔴 **Red** - Error, expired, cancelled, danger
- 🟣 **Purple** - Premium, special features

### Animations:
- Staggered entrance for list items
- Smooth toggle switches
- Hover lift effects on cards
- Expansion/collapse transitions
- Bar chart growth animations

### Mobile Optimization:
- Responsive grid layouts (1 col → 2 col → 4 col)
- Touch-friendly button sizes
- Scrollable containers for long content
- Card-based design for easy scanning

---

## Next Steps
1. ✅ All 6 driver pages built
2. ✅ Routing configured
3. ⏳ Connect to backend APIs
4. ⏳ Integrate real-time ride requests (WebSocket)
5. ⏳ Implement UPI QR code generation
6. ⏳ Add Google Maps navigation integration
7. ⏳ Connect AI chatbot (OpenAI/Dialogflow)
8. ⏳ Build driver profile page
9. ⏳ Add payment gateway for subscriptions
10. ⏳ Implement push notifications

---

## File Structure

```
src/pages/driver/
├── DriverDashboard.jsx      # Main wrapper with routing
├── Home.jsx                 # Ride requests & active ride
├── Earnings.jsx             # Analytics & charts
├── VehicleManagement.jsx    # Vehicles & documents
├── Subscriptions.jsx        # Subscription plans
├── History.jsx              # Ride history
├── Notifications.jsx        # Notifications & AI support
└── index.js                 # Page exports
```

---

## Development Commands

```bash
# Start development server
npm run dev

# Build for production
npm run build

# Preview production build
npm run preview
```

---

## Commission Savings Calculator

Based on **₹28,500 monthly earnings**:

| Plan | Commission | Deduction | Net | Subscription | Final Net | **Savings** |
|------|-----------|-----------|-----|--------------|-----------|------------|
| Free | 20% | ₹5,700 | ₹22,800 | ₹0 | ₹22,800 | ₹0 |
| Silver | 15% | ₹4,275 | ₹24,225 | ₹499 | ₹23,726 | **+₹926** |
| Gold | 10% | ₹2,850 | ₹25,650 | ₹899 | ₹24,751 | **+₹1,951** |
| Platinum | 5% | ₹1,425 | ₹27,075 | ₹1,499 | ₹25,576 | **+₹2,776** |

**Key Insight:** Higher earnings = greater savings with premium plans!

---

**Note:** All pages use mock data. Connect to real APIs for production use.
