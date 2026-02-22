# Customer Dashboard - Feature Documentation

## Overview
The customer dashboard is a comprehensive ride booking and management interface with 6 main pages, mobile-responsive design, and bottom navigation for mobile devices.

## Pages

### 1. Home (`/customer`)
**Purpose:** Main booking interface with quick access to common features

**Features:**
- 🚗 **Ride Booking Form:** Pickup and destination search with autocomplete
- 🎤 **Voice Booking:** Microphone button to book rides via voice (placeholder for voice API integration)
- 🛡️ **Insurance Toggle:** ₹5/month ride protection insurance option
- ⚡ **Ride Recommendations:** 3 options - Fastest, Safest, Cheapest with estimated time and fare
- 🔄 **Frequent Rides:** Quick access to commonly used routes (Home 🏠, Office 🏢, Airport ✈️)
- 📍 **Nearby Places:** Popular destinations with distance (Coffee Shop, Mall, Park, Cinema)
- 🎁 **Active Coupons:** Promotional offers with expiration timers

**Components Used:** Card, Button, SearchBar, Input

---

### 2. Ride Tracking (`/customer/tracking`)
**Purpose:** Live ride monitoring and driver information

**Features:**
- 🗺️ **Map Placeholder:** Ready for Google Maps/Mapbox integration with animated car marker
- 👤 **Driver Details:** Name, rating, vehicle info, phone, and message buttons
- ⏱️ **ETA Card:** Estimated time of arrival with clock icon
- 📏 **Distance Card:** Remaining distance to destination
- 💰 **Fare Breakdown:**
  - Base Fare
  - Distance Charge
  - Time Charge
  - Insurance (if opted)
  - Discount (if applicable)
  - **Total** in green

**Animation:** Framer Motion bounce effect on car marker

---

### 3. Payments (`/customer/payments`)
**Purpose:** Wallet management and payment methods

**Features:**
- 💳 **Wallet Balance:** Gradient card showing current balance (₹2450.75)
- ➕ **Add Money:** Modal with custom amount input + quick select buttons [₹100, ₹250, ₹500, ₹1000]
- 📸 **QR Scanner:** Modal with camera placeholder for UPI QR code scanning + upload option
- 💳 **Saved Cards:** List of credit/debit cards with Visa/Mastercard badges
- 🌐 **Payment Integrations:** Stripe and PayPal buttons (ready for API integration)
- 📜 **Transaction History:** Last 10 transactions with debit/credit indicators
  - Red arrow up (↗️) for debits
  - Green arrow down (↙️) for credits

**Modals:** Add Money, QR Scanner

---

### 4. History (`/customer/history`)
**Purpose:** Past rides with rating and feedback system

**Features:**
- 📊 **Stats Overview:** 4 cards showing:
  - Total Rides
  - Total Spent
  - Average Rating
  - Total Distance
- 🔍 **Filters:** All Rides | Completed | Cancelled
- 📅 **Last 30 Days:** Rides from the past month
- 🚗 **Ride Cards:** Each showing:
  - Date and time
  - Pickup → Destination with route visualization (blue/red dots with dashed line)
  - Driver name and vehicle
  - Fare amount
  - Star rating button
- ⭐ **Rating Modal:**
  - 5-star rating system (clickable stars)
  - Quick feedback tags: Clean Car, Safe Driving, Polite, On Time, Good Music
  - Additional feedback textarea

**Animation:** Staggered card entrance with Framer Motion

---

### 5. Support (`/customer/support`)
**Purpose:** AI-powered customer support and help center

**Features:**
- 📞 **Contact Options:**
  - 💬 **Live Chat:** 24/7 availability
  - ☎️ **Call:** 1800-123-4567
  - 📧 **Email:** support@rideapp.com
- 🤖 **AI Chat Copilot:**
  - Real-time chat interface with bot icon
  - Auto-scroll to latest message
  - Quick question buttons for common queries
  - Simulated bot response (1s delay) - ready for AI API integration
- ❓ **Quick Questions:** Pre-filled prompts
  - "How to cancel a ride?"
  - "Where is my rider?"
  - "Payment issues"
- 📚 **FAQs:** Accordion-style Q&A section
- 🎫 **Recent Support Tickets:** Status tracking (In Progress, Resolved)

**Bot Integration:** Ready for OpenAI/Google AI/Azure Bot Service

---

### 6. Services (`/customer/services`)
**Purpose:** Courier and package delivery booking

**Features:**
- 📦 **Service Booking Form:**
  - Pickup location (SearchBar with autocomplete)
  - Drop location (SearchBar with autocomplete)
  - Package type dropdown (Documents, Small, Medium, Large)
  - Date & time picker
- 🚚 **Service Options:**
  - 📄 **Document Delivery:** ₹49, 30-45 min
  - 📦 **Package Courier:** ₹99, 1-2 hours
  - 🏍️ **Bike Courier:** ₹69, 20-30 min
  - 🚛 **Truck Service:** ₹499, 2-4 hours
- 📜 **Recent Deliveries:** Last 5 deliveries with status
- ✨ **Feature Cards:**
  - 🛡️ Insured Delivery
  - ⏱️ Real-time Tracking
  - 💰 Best Prices

---

## Mobile Navigation

### Bottom Navigation Bar
**Visible:** Mobile and tablet only (`md:hidden`)
**Position:** Fixed bottom with z-50
**Tabs:** 5 navigation items
1. 🏠 **Home** → `/customer`
2. 🚚 **Services** → `/customer/services`
3. 📦 **Track** → `/customer/tracking`
4. 💬 **Support** → `/customer/support`
5. 👤 **Profile** → `/customer/profile`

**Features:**
- Active tab indicator (blue bar at top)
- Smooth transition animation with `layoutId`
- Touch feedback (scale 0.9 on tap)
- Icon and text color change on active state

---

## Sidebar Navigation (Desktop)
**Visible:** Desktop only (≥768px)
**Items:**
1. 🏠 Home
2. 🚗 Track Ride
3. 🚚 Services
4. 💳 Payments
5. ⏱️ History
6. 💬 Support
7. 🎁 Offers (placeholder)
8. 🛡️ Safety (placeholder)
9. 👤 Profile (placeholder)

---

## Routing Structure

```javascript
/customer
  ├── /                → Home (Booking)
  ├── /tracking        → Ride Tracking
  ├── /services        → Courier Services
  ├── /payments        → Wallet & Payments
  ├── /history         → Ride History
  ├── /support         → AI Support
  ├── /offers          → Offers (TBD)
  ├── /safety          → Safety Center (TBD)
  └── /profile         → User Profile (TBD)
```

---

## Pending Integrations

### Third-Party APIs to Integrate:
1. **Maps:** Google Maps API or Mapbox for live tracking
2. **Voice:** Web Speech API or Google Cloud Speech-to-Text
3. **Payments:** Stripe, PayPal, Razorpay for payment processing
4. **QR Scanner:** HTML5 getUserMedia() or third-party library
5. **AI Chat:** OpenAI GPT-4, Google Dialogflow, or Azure Bot Service

### Backend APIs to Connect:
- `POST /api/rides` - Create new ride booking
- `GET /api/rides/:id/track` - Get live ride location
- `POST /api/wallet/add-money` - Add money to wallet
- `POST /api/rides/:id/rate` - Submit ride rating
- `POST /api/support/chat` - Send chat message to AI
- `POST /api/courier/book` - Book courier service

---

## Tech Stack
- **React 19.2.0:** Component library
- **React Router 7.13.0:** Client-side routing
- **Framer Motion 12.34.0:** Animations
- **Lucide React 0.563.0:** Icon library
- **Tailwind CSS 3.4.19:** Styling
- **Zustand 5.0.11:** State management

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

## Next Steps
1. ✅ All 6 customer pages built
2. ✅ Bottom navigation integrated
3. ✅ Routing configured
4. ⏳ Build Profile page
5. ⏳ Connect to backend APIs
6. ⏳ Integrate third-party services (Maps, Payments, AI)
7. ⏳ Add real-time WebSocket for live tracking
8. ⏳ Implement authentication flow
9. ⏳ Add unit tests

---

## File Structure

```
src/pages/customer/
├── CustomerDashboard.jsx    # Main wrapper with routing
├── Home.jsx                 # Ride booking page
├── RideTracking.jsx         # Live tracking page
├── Payments.jsx             # Wallet & payments
├── History.jsx              # Ride history & ratings
├── Support.jsx              # AI support chat
├── Services.jsx             # Courier booking
└── index.js                 # Page exports

src/components/common/
└── BottomNavigation.jsx     # Mobile bottom nav bar
```

---

**Note:** All pages use mock data. Connect to real APIs for production use.
