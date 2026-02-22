# Admin Dashboard Documentation

## Overview
The **Admin Dashboard** is a comprehensive analytics and management platform for the Ride Aggregator application. It provides real-time monitoring, user management, driver verification, pricing configuration, support ticketing, safety incident tracking, AI observability, business analytics, and system settings.

---

## 📊 Dashboard Pages (9 Pages)

### 1. **Live Monitor** (`/admin`)
**Purpose:** Real-time monitoring of active rides, drivers, customers, and revenue

**Features:**
- 4 live stats cards:
  - Active Rides: 342
  - Active Drivers: 856
  - Active Customers: 1,243
  - Revenue Today: ₹125,430
- Map placeholder with animated markers (5 dots)
- Live activity feed (15 recent events)
- Active rides table with:
  - Driver & Customer names
  - Pickup → Destination routes
  - Status badges (in-progress blue, picking-up yellow)
  - ETA with Clock icon
  - Fare amounts

**Tech Stack:**
- Framer Motion for animated markers
- Gradient background for map placeholder
- StatsCard component for metrics

---

### 2. **User Management** (`/admin/users`)
**Purpose:** CRUD operations for customers, drivers, and admins

**Features:**
- Search bar with icon overlay
- Role filter dropdown (all/customer/driver/admin)
- User table with 8 columns:
  - Avatar with initials
  - Name & Email
  - Phone number
  - Role badges (customer blue, driver purple, admin yellow)
  - Status badges (active green, inactive gray, suspended red)
  - Join date
  - Total rides
  - Actions (Edit/Delete buttons)
- Pagination controls (Previous/1/2/3/Next)
- Add User modal with 4 inputs (name/email/phone/role)
- Edit User modal with pre-filled data + status selector
- 10 items per page with currentPage state

**Mock Data:** 8 users including Alice Johnson (customer, 45 rides), Bob Smith (driver, 234 rides)

---

### 3. **Driver Management** (`/admin/drivers`)
**Purpose:** Driver verification and document status tracking

**Features:**
- 4 stats cards:
  - Total Drivers: 5
  - Verified: 2
  - Pending: 1
  - Active: 3
- Search and verification status filter
- Driver table with:
  - Verification icons (CheckCircle green/AlertCircle red/Clock yellow)
  - Driver info (name, email, phone, vehicle)
  - Document issues counter
  - Rating with stars
  - Join date
  - Actions (View/Suspend buttons)
- Document tracking system:
  - 5 document types: License, RC, Insurance, PUC, Permit
  - Status options: verified/pending/expired/expiring
  - Color-coded alerts for document issues
- Pagination matching UserManagement pattern

**Mock Data:** 5 drivers with complete document status (John Smith all verified except PUC expiring)

---

### 4. **Pricing Rules** (`/admin/pricing`)
**Purpose:** Configure fare calculation rules and commission rates

**Features:**
- Fare formula preview card:
  - Formula: `Fare = Base (₹50) + (Distance × ₹12/km) + (Time × ₹2/min) × Surge Multiplier`
  - Example calculation: 10km in 25min during peak = ₹327
- 8 editable pricing rules in 2-column grid:
  1. Base Fare: ₹50 (fixed)
  2. Per Kilometer: ₹12 (distance)
  3. Per Minute: ₹2 (time)
  4. Peak Hour Surge: 1.5x (surge)
  5. Night Surge: 1.3x (surge)
  6. Cancellation Fee: ₹30 (penalty)
  7. Platform Commission: 20% (commission)
  8. Minimum Distance: 2 km (threshold)
- Toggle switches for active/inactive status (peer-checked CSS)
- Edit mode with editingId state
- Color-coded type badges (7 different colors)
- Save/Cancel buttons in edit mode

---

### 5. **Support Tickets** (`/admin/support`)
**Purpose:** Customer and driver support ticket management

**Features:**
- 4 stats cards (total: 5, open: 2, in-progress: 2, resolved: 1)
- Search and status filter (all/open/in-progress/resolved)
- 5 mock tickets with realistic scenarios:
  - Payment not reflected (customer, high priority)
  - Document verification delay (driver, medium priority)
  - Wrong route taken (customer, high priority)
  - Account suspension appeal (driver, medium priority)
  - Coupon code error (customer, low priority)
- Expandable ticket with AnimatePresence:
  - Height: 'auto' animation
  - Message threads with sender/text/time
  - Response input field
  - Action buttons (Mark Resolved, Assign to Team)
- Priority badges (high red, medium orange, low blue)
- User type badges (customer blue, driver purple)
- Status badges (open red, in-progress yellow, resolved green)

---

### 6. **Safety Incidents** (`/admin/safety`)
**Purpose:** Monitor and investigate safety-related incidents

**Features:**
- 4 stats cards (total: 5, critical: 2, investigating: 2, resolved: 2)
- Search and severity filter (all/critical/high/medium/low)
- 5 incident types:
  - SOS Alert (critical)
  - Route Deviation (high)
  - Speeding Alert (medium)
  - Accident Report (critical)
  - Harassment Complaint (high)
- Each incident card displays:
  - Incident ID (e.g., SI001)
  - Severity badge with color-coded border (red/orange/yellow/blue)
  - Status badge (investigating yellow, resolved green, closed gray)
  - Type, description, ride ID
  - Customer & driver names
  - Location with MapPin icon
  - GPS coordinates
  - Timestamp
- Expandable details with AnimatePresence:
  - Ride ID
  - GPS coordinates
  - Action taken
  - Investigation notes
  - Action buttons: Contact Customer, Contact Driver, View on Map, Mark Resolved
- Safety protocol notice at bottom with 4 key rules

**Mock Data:** 5 realistic incidents with complete investigation details

---

### 7. **AI Observability** (`/admin/ai`)
**Purpose:** LangSmith integration placeholder for AI/ML monitoring

**Features:**
- LangSmith connection card with gradient background (purple-blue)
- "Connect LangSmith Account" CTA button
- 4 placeholder metrics cards (opacity-50):
  - Total AI Requests: --
  - Avg Response Time: -- ms
  - Token Cost (Month): $--
  - Error Rate: --%
- LangSmith features list (5 items):
  - Trace Visualization
  - Performance Metrics
  - Debug Tools
  - Dataset Management
  - Production Monitoring
- Use cases in Ride App (5 items):
  - Customer Support chatbot
  - Driver Support AI assistant
  - Voice Booking speech-to-text
  - Route Optimization ML
  - Fraud Detection anomaly detection
- 5-step integration guide with numbered circles
- Documentation links (View LangSmith Docs, Integration Guide)

**Tech Stack:**
- Zap icon for LangSmith branding
- Gradient card styling
- Step-by-step integration tutorial

---

### 8. **Reports & Analytics** (`/admin/reports`)
**Purpose:** Business insights with Recharts graphs and KPIs

**Features:**
- Date range selector (7 days/30 days/90 days/1 year)
- Export buttons (PDF, CSV)
- 4 KPI cards with trending indicators:
  - Total Revenue: ₹4.05L (+15.3%)
  - Total Rides: 3,030 (+12.8%)
  - Active Users: 1,243 (+8.5%)
  - Avg Wait Time: 4.2 min (-0.8 min improvement)

**Recharts Graphs:**
1. **Revenue Trend LineChart** (7 days):
   - X-axis: Dates with formatted labels (Feb 4 - Feb 10)
   - Y-axis: Revenue in ₹k format
   - Green line with strokeWidth: 3, dot radius: 5

2. **Hourly Rides BarChart** (Today):
   - 8 time points (12 AM, 3 AM, 6 AM, 9 AM, 12 PM, 3 PM, 6 PM, 9 PM)
   - Blue bars with rounded tops (radius: [8, 8, 0, 0])
   - Peak hours: 6 PM (456 rides), 9 AM (342 rides)

3. **Ride Type Distribution PieChart**:
   - 4 segments: Economy 45%, Premium 30%, Shared 15%, Luxury 10%
   - Custom colors: blue, purple, green, orange
   - Percentage labels on chart
   - Legend grid below (2 columns)

4. **Driver Performance BarChart** (horizontal):
   - 4 categories with color coding:
     - Excellent (5★): 342 drivers (green)
     - Good (4-5★): 456 drivers (blue)
     - Average (3-4★): 178 drivers (orange)
     - Below Avg (<3★): 45 drivers (red)
   - Horizontal layout with Y-axis categories (width: 120)

5. **User Growth AreaChart** (6 months):
   - Stacked areas for customers (blue) and drivers (purple)
   - Data: Aug to Feb showing growth from 8.5k → 18.5k customers
   - Y-axis in k format (e.g., 15k)
   - fillOpacity: 0.6 for both areas

**Summary Stats (3 cards with gradients):**
- Completion Rate: 94.2% (+2.1%) — green gradient
- Avg Ride Distance: 12.4 km (+0.8 km) — blue gradient
- Avg Ride Fare: ₹238 (+₹12) — purple gradient

**Tech Stack:**
- Recharts library with ResponsiveContainer
- CartesianGrid, XAxis, YAxis, Tooltip, Legend
- Custom formatters for currency and dates
- Gradient backgrounds for summary cards

---

### 9. **System Settings** (`/admin/settings`)
**Purpose:** Application configuration and system preferences

**Features:**

**General Settings:**
- App Name: RideFlow
- Support Email: support@rideflow.com
- Support Phone: +91 1800-123-4567
- Timezone selector (4 options): Asia/Kolkata, America/New_York, Europe/London, Asia/Tokyo
- Currency selector (4 options): INR ₹, USD $, EUR €, GBP £
- Language selector (4 options): English, Hindi, Spanish, French

**Feature Flags (4 toggles with peer-checked CSS):**
1. Maintenance Mode (red when active) — Disable app for maintenance
2. New User Signups (green when active) — Allow registrations
3. Surge Pricing (green when active) — Enable dynamic pricing
4. Real-Time Tracking (green when active) — Enable GPS tracking

**Notification Settings (3 toggles):**
1. Push Notifications — Mobile push alerts
2. Email Notifications — Receipts and updates
3. SMS Notifications — OTPs and critical updates

**API Keys Management (4 keys with masked values):**
- Google Maps API: AIzaSy***xYz
- Razorpay Payment: rzp_test_***
- Twilio SMS: AC***ab
- Firebase Cloud Messaging: AAAA***
- Each with "Update" button

**Database & Backup:**
- Last Backup: Feb 10, 2024 at 2:00 AM
- Automatic Backups: Daily at 2:00 AM IST
- Database Size: 2.4 GB / 10 GB used
- Action buttons: Backup Now, Configure, View Details

**Audit Logs (3 recent entries):**
- Admin updated pricing rules (2 hours ago) — green dot
- New driver account approved (5 hours ago) — blue dot
- System settings modified (1 day ago) — yellow dot
- "View All Logs" button

**Tech Stack:**
- Toggle switches with peer-checked Tailwind utility
- Masked API keys with "Update" buttons
- Color-coded status indicators (green/blue/yellow dots)
- Settings grouped by category in separate Card components

---

## 🎨 Design Patterns

### Color System
- **Blue:** User management, info alerts
- **Green:** Success states, revenue, verified status
- **Purple:** Drivers, premium features, AI branding
- **Red:** Critical incidents, errors, suspended status
- **Yellow:** Warnings, pending status, in-progress
- **Orange:** Medium priority, alerts

### Component Patterns
- **StatsCard:** Live metrics with icon, value, label
- **Card:** Container with padding, shadow, rounded corners
- **Button:** Primary/outline/ghost variants with icon support
- **Input:** Text fields with focus ring (ring-2 ring-blue-500)
- **Modal:** Animated overlay with AnimatePresence
- **Badge:** Rounded pills with color-coded status
- **Toggle:** Peer-checked CSS for feature flags

### Layout Structure
- Sidebar navigation with 9 items
- Top header with page title and action buttons
- Responsive grid layouts (1/2/4 columns)
- Expandable sections with AnimatePresence
- Pagination controls for large tables

---

## 🔌 Pending Integrations

### Real-Time Features
- [ ] **WebSocket Connection:** Live updates for rides, drivers, customers
- [ ] **Map Integration:** Google Maps API for location tracking
- [ ] **GPS Tracking:** Real-time driver location on LiveMonitor map

### External Services
- [ ] **LangSmith API:** AI observability and LLM tracing
- [ ] **Payment Gateway:** Razorpay for revenue tracking
- [ ] **SMS Gateway:** Twilio for notifications
- [ ] **Email Service:** SendGrid/AWS SES for alerts
- [ ] **Push Notifications:** Firebase Cloud Messaging

### Database & Backend
- [ ] **REST API:** Connect to backend for CRUD operations
- [ ] **Authentication:** JWT token-based admin auth
- [ ] **Audit Logs:** Database logging for all admin actions
- [ ] **Backup System:** Automated database backups

### Analytics
- [ ] **Data Export:** PDF and CSV generation for reports
- [ ] **Custom Date Ranges:** Dynamic data fetching based on selected range
- [ ] **Advanced Filters:** Multi-column filtering and sorting
- [ ] **Real-Time Charts:** WebSocket updates for Recharts graphs

---

## 🚀 Tech Stack

### Core Libraries
- **React 19.2.0:** Latest React with hooks
- **React Router 7.13.0:** Nested routing for 9 dashboard pages
- **Vite 8.0.0-beta.13:** Fast build tool
- **Tailwind CSS 3.4.19:** Utility-first styling

### UI Components
- **Framer Motion 12.34.0:** Animations for expandable sections, modals, markers
- **Lucide React 0.563.0:** Icon library for all pages
- **Recharts:** Charts library for Reports & Analytics page

### State Management
- **Zustand 5.0.11:** Global state for auth and filters
- **useState:** Component-level state for modals, pagination, editing

### Styling Patterns
- **peer-checked:** Tailwind peer utility for toggle switches
- **AnimatePresence:** Exit animations for expandable content
- **Gradient backgrounds:** from-color-50 to-color-100 patterns
- **Color-coded borders:** border-l-4 for severity indicators

---

## 📁 File Structure

```
src/pages/admin/
├── AdminDashboard.jsx         # Main routing wrapper with 9 routes
├── LiveMonitor.jsx            # Real-time monitoring (342 rides, 856 drivers)
├── UserManagement.jsx         # CRUD for users (8 mock users, pagination)
├── DriverManagement.jsx       # Driver verification (5 drivers, documents)
├── PricingRules.jsx           # Fare calculator (8 rules, formula preview)
├── SupportTickets.jsx         # Ticket system (5 tickets, conversations)
├── SafetyIncidents.jsx        # Incident log (5 incidents, GPS tracking)
├── AIObservability.jsx        # LangSmith placeholder (integration guide)
├── ReportsAnalytics.jsx       # Recharts graphs (5 charts, KPIs)
├── SystemSettings.jsx         # Config panel (flags, API keys, backup)
└── index.js                   # Barrel exports for all 10 components
```

---

## 🎯 Key Features Summary

### Data Tables (5 pages)
- User Management: 8 columns, search, role filter, pagination
- Driver Management: Verification status, document tracking
- Support Tickets: Status filter, priority badges, expandable threads
- Safety Incidents: Severity filter, GPS coordinates, investigation logs
- Live Monitor: Active rides table with 5 columns

### Charts & Graphs (Reports page)
- LineChart: Revenue trend (7 days)
- BarChart: Hourly rides (8 time slots)
- PieChart: Ride type distribution (4 segments)
- BarChart (horizontal): Driver performance (4 categories)
- AreaChart: User growth (6 months, stacked)

### CRUD Operations (2 pages)
- User Management: Add/Edit/Delete users with modals
- Pricing Rules: Edit fare rules with toggle switches

### Real-Time Monitoring (LiveMonitor)
- 4 stats cards with live metrics
- Animated map markers (Framer Motion)
- Live activity feed (15 events)
- Active rides table (5 ongoing rides)

### Configuration (SystemSettings)
- General settings (7 fields)
- Feature flags (4 toggles)
- Notification settings (3 toggles)
- API keys (4 services)
- Database backup controls
- Audit logs viewer

---

## 🔐 Security Considerations

### Planned Security Features
- [ ] **Role-Based Access Control (RBAC):** Admin-only access to dashboard
- [ ] **API Key Management:** Secure storage with masking
- [ ] **Audit Logging:** All admin actions tracked with timestamps
- [ ] **Session Timeout:** Auto-logout after inactivity
- [ ] **Two-Factor Authentication:** OTP for admin login
- [ ] **Data Encryption:** At-rest and in-transit encryption

---

## 📊 Mock Data Summary

### LiveMonitor
- Active Rides: 342, Active Drivers: 856, Active Customers: 1,243, Revenue: ₹125,430
- 15 activity feed events
- 5 active rides with complete details

### UserManagement
- 8 users: 5 customers, 2 drivers, 1 admin
- Roles: customer/driver/admin
- Statuses: active/inactive/suspended

### DriverManagement
- 5 drivers with verification status
- 5 document types per driver
- Document statuses: verified/pending/expired/expiring

### PricingRules
- 8 pricing rules with values and units
- Rule types: fixed/distance/time/surge/penalty/commission/threshold

### SupportTickets
- 5 tickets with priorities (high/medium/low)
- User types: customer/driver
- Statuses: open/in-progress/resolved

### SafetyIncidents
- 5 incidents with severities (critical/high/medium)
- Incident types: SOS Alert, Route Deviation, Speeding, Accident, Harassment
- Investigation statuses: investigating/resolved/closed

### ReportsAnalytics
- 7 days revenue data (₹45k - ₹72k daily)
- 8 hourly ride counts (23 - 456 rides)
- 4 ride types (Economy 45%, Premium 30%, Shared 15%, Luxury 10%)
- 6 months user growth (8.5k → 18.5k customers)
- 4 driver performance categories (1,021 total drivers)

---

## 🎬 Next Steps

1. **Backend Integration:** Replace mock data with REST API calls
2. **WebSocket Setup:** Real-time updates for LiveMonitor
3. **Map Integration:** Google Maps API for location tracking
4. **LangSmith Connection:** AI observability dashboard activation
5. **Export Functionality:** PDF and CSV generation for reports
6. **Authentication:** JWT-based admin login system
7. **Database Backup:** Automated backup scheduling
8. **Notification System:** Push, email, and SMS alerts
9. **Advanced Filters:** Multi-column sorting and filtering
10. **Mobile Responsive:** Optimize all pages for tablet/mobile views

---

## 📝 Notes
- All 9 pages are fully functional with mock data
- Recharts library installed and configured (40 packages)
- Routing structure matches DriverDashboard pattern
- Design system consistent across all pages
- No TypeScript/JSX compilation errors
- Ready for backend integration

**Last Updated:** February 2024
