# Ride Aggregator - Project Documentation

## 📋 Project Overview

This is a comprehensive, production-ready Ride Aggregator Web Application featuring three specialized dashboards (Customer, Driver, and Admin) with modern UI/UX, state management, and responsive design.

## 🗂️ Complete File Structure

```
ride-aggregator/
│
├── public/                          # Static assets
│
├── src/
│   ├── assets/                      # Images, fonts, etc.
│   │
│   ├── components/
│   │   ├── common/                  # Reusable UI components
│   │   │   ├── Button.jsx           # Versatile button with variants & animations
│   │   │   ├── Card.jsx             # Animated card with hover effects
│   │   │   ├── Input.jsx            # Form input with validation
│   │   │   ├── Modal.jsx            # Animated modal dialog
│   │   │   ├── SearchBar.jsx        # Autocomplete search component
│   │   │   ├── StatsCard.jsx        # Statistics display card
│   │   │   └── index.js             # Component exports
│   │   │
│   │   ├── layout/                  # Layout components
│   │   │   ├── Sidebar.jsx          # Navigation sidebar with icons
│   │   │   ├── Navbar.jsx           # Top navbar with notifications & profile
│   │   │   ├── DashboardLayout.jsx  # Main layout wrapper
│   │   │   └── index.js             # Layout exports
│   │   │
│   │   ├── customer/                # Customer-specific components (extensible)
│   │   ├── driver/                  # Driver-specific components (extensible)
│   │   └── admin/                   # Admin-specific components (extensible)
│   │
│   ├── pages/
│   │   ├── LandingPage.jsx          # Landing page with role selection
│   │   ├── customer/
│   │   │   └── CustomerDashboard.jsx # Customer dashboard with ride booking
│   │   ├── driver/
│   │   │   └── DriverDashboard.jsx   # Driver dashboard with ride management
│   │   └── admin/
│   │       └── AdminDashboard.jsx    # Admin dashboard with analytics
│   │
│   ├── store/                       # Zustand state management
│   │   ├── authStore.js             # Authentication & user state
│   │   └── rideStore.js             # Ride management state
│   │
│   ├── services/
│   │   └── api.js                   # Axios API client with interceptors
│   │
│   ├── utils/
│   │   ├── formatters.js            # Date, currency, time formatting
│   │   └── validators.js            # Form validation functions
│   │
│   ├── hooks/                       # Custom React hooks (extensible)
│   │
│   ├── App.jsx                      # Main app with routing
│   ├── main.jsx                     # App entry point
│   └── index.css                    # Tailwind imports & custom styles
│
├── .env                             # Environment variables
├── .env.example                     # Environment template
├── .gitignore                       # Git ignore rules
├── eslint.config.js                 # ESLint configuration
├── index.html                       # HTML entry point
├── package.json                     # Dependencies & scripts
├── postcss.config.js                # PostCSS configuration
├── tailwind.config.js               # Tailwind CSS configuration
├── vite.config.js                   # Vite configuration
└── README.md                        # Project documentation
```

## 🎨 Component Details

### Common Components

#### Button.jsx
- **Variants**: primary, secondary, danger, success, outline, ghost
- **Sizes**: sm, md, lg
- **Features**: Icon support, disabled state, Framer Motion animations
- **Usage**: `<Button variant="primary" size="md" icon={Icon}>Click Me</Button>`

#### Card.jsx
- **Features**: Hover animations, customizable styles, onClick support
- **Props**: `hoverable`, `className`, `onClick`
- **Animation**: Fade-in on mount, lift on hover

#### SearchBar.jsx
- **Features**: Autocomplete, suggestions dropdown, clear button
- **Props**: `placeholder`, `suggestions`, `onSearch`, `onSelect`
- **Animations**: Dropdown slide animation

#### Input.jsx
- **Features**: Label, error message, icon support, validation
- **Props**: `label`, `error`, `icon`, all standard input props

#### Modal.jsx
- **Features**: Backdrop blur, animations, size variants
- **Sizes**: sm, md, lg, xl
- **Animations**: Fade backdrop, scale & slide content

#### StatsCard.jsx
- **Features**: Icon, trend indicator, color variants
- **Props**: `title`, `value`, `icon`, `trend`, `trendValue`, `color`
- **Colors**: blue, green, yellow, red, purple

### Layout Components

#### Sidebar.jsx
- **Features**: Logo, navigation items with icons, active state
- **Props**: `items` (array of nav items), `userRole`
- **Animations**: Chevron on active item

#### Navbar.jsx
- **Features**: Welcome message, notifications dropdown, profile menu
- **Dropdowns**: Notifications with unread badges, profile with logout
- **Animations**: Dropdown fade & slide

#### DashboardLayout.jsx
- **Features**: Combines Sidebar + Navbar, content wrapper
- **Props**: `children`, `sidebarItems`, `userRole`
- **Structure**: Fixed sidebar (64px wide), fixed navbar (16px height)

## 📄 Pages Overview

### LandingPage.jsx
- Hero section with gradient background
- Three role selection cards (Customer, Driver, Admin)
- Features section
- Responsive design
- Framer Motion animations on scroll

### Customer Dashboard
**Features:**
- Stats cards (Total Rides, Total Spent, Saved with Offers, Safety Score)
- Ride booking form with autocomplete search
- Vehicle type selection (Ride, Premium, Bike, Courier)
- Recent rides history
- Active offers & promo codes
- Refer & earn section

**Sidebar Navigation:**
- Home, My Rides, History, Wallet, Offers, Safety, Profile

### Driver Dashboard
**Features:**
- Stats cards (Today's Rides, Earnings, Rating, Active Hours)
- Online/Offline toggle switch
- Ride requests with accept/decline
- Recent earnings breakdown
- Weekly summary
- Performance metrics (Acceptance Rate, Rating, Customers, Response Time)

**Sidebar Navigation:**
- Home, Active Rides, Earnings, History, Ratings, Navigation, Profile

### Admin Dashboard
**Features:**
- Stats cards (Total Users, Active Drivers, Total Revenue, Today's Rides)
- Search bar with quick actions
- Analytics overview (Uptime, Completion Rate, Avg Rating, Growth)
- Recent users management
- Recent rides monitoring
- System alerts panel

**Sidebar Navigation:**
- Dashboard, Users, Drivers, Rides, Revenue, Analytics, Safety, Settings

## 🔄 State Management

### authStore.js
**State:**
- `user`: Current user object
- `userRole`: 'customer' | 'driver' | 'admin'
- `isAuthenticated`: Boolean

**Actions:**
- `login(userData, role)`: Set user and role
- `logout()`: Clear user data
- `updateUser(userData)`: Update user info
- `setRole(role)`: Change user role

### rideStore.js
**State:**
- `rides`: Array of all rides
- `activeRide`: Current active ride
- `rideHistory`: Past rides

**Actions:**
- `setRides(rides)`: Set all rides
- `setActiveRide(ride)`: Set current ride
- `addRide(ride)`: Add new ride
- `updateRide(rideId, updates)`: Update specific ride
- `setRideHistory(history)`: Set ride history

## 🌐 API Services

### Authentication APIs
- `login(credentials)`: User login
- `register(userData)`: User registration
- `logout()`: User logout

### Ride APIs
- `createRide(rideData)`: Create new ride
- `getRides(params)`: Get rides with filters
- `getRideById(id)`: Get specific ride
- `updateRide(id, updates)`: Update ride
- `cancelRide(id)`: Cancel ride
- `acceptRide(id)`: Driver accepts ride
- `completeRide(id)`: Complete ride

### User APIs
- `getProfile()`: Get user profile
- `updateProfile(data)`: Update profile
- `getDrivers(params)`: Get drivers list
- `getCustomers(params)`: Get customers list

### Admin APIs
- `getAnalytics()`: Get platform analytics
- `getUsers(params)`: Get users list
- `getRevenue(params)`: Get revenue data
- `updateUserStatus(id, status)`: Update user status

## 🛠️ Utilities

### formatters.js
- `formatCurrency(amount)`: Format as USD currency
- `formatDate(date)`: Format date (e.g., "Jan 15, 2026")
- `formatTime(date)`: Format time (e.g., "02:30 PM")
- `formatDateTime(date)`: Combined date and time
- `getTimeAgo(date)`: Relative time (e.g., "2 hours ago")

### validators.js
- `validateEmail(email)`: Email format validation
- `validatePhone(phone)`: Phone number validation
- `validatePassword(password)`: Password strength check
- `validateRequired(value)`: Required field check

## 🎭 Animations

### Framer Motion Animations
1. **Page Transitions**: Fade in with slide up
2. **Card Hover**: Lift effect with shadow
3. **Button Interactions**: Scale on press
4. **Modal**: Backdrop fade, content scale
5. **Dropdown**: Slide down with fade

### Tailwind Custom Animations
- `fade-in`: 0.5s opacity transition
- `slide-up`: 0.5s upward slide
- `slide-down`: 0.5s downward slide

## 🎨 Design System

### Colors
- **Primary**: Blue (blue-600, blue-700)
- **Success**: Green (green-600, green-700)
- **Warning**: Yellow (yellow-600, yellow-700)
- **Danger**: Red (red-600, red-700)
- **Info**: Purple (purple-600, purple-700)
- **Background**: Gray-50
- **Text**: Gray-900, Gray-600, Gray-500

### Typography
- **Heading 1**: text-5xl font-bold
- **Heading 2**: text-3xl font-bold
- **Heading 3**: text-2xl font-bold
- **Body**: text-base
- **Small**: text-sm
- **Extra Small**: text-xs

### Spacing
- **Card Padding**: p-6 (24px)
- **Section Gap**: gap-6 (24px)
- **Component Gap**: gap-4 (16px)
- **Small Gap**: gap-2 (8px)

### Shadows
- **Card**: shadow-md
- **Card Hover**: shadow-xl
- **Modal**: shadow-2xl

### Border Radius
- **Cards**: rounded-xl (12px)
- **Buttons**: rounded-lg (8px)
- **Inputs**: rounded-lg (8px)
- **Avatars**: rounded-full

## 📱 Responsive Design

### Mobile (< 768px)
- Single column layouts
- Stacked navigation
- Full-width components
- Touch-optimized buttons

### Tablet (768px - 1024px)
- Two-column grids
- Visible sidebar
- Optimized spacing

### Desktop (> 1024px)
- Multi-column layouts
- Fixed sidebar & navbar
- Enhanced hover effects
- Optimal spacing

## 🔐 Authentication Flow

1. User lands on LandingPage
2. Selects role (Customer/Driver/Admin)
3. Mock login via `authStore.login()`
4. Redirected to role-specific dashboard
5. Protected routes check authentication
6. Logout clears state and redirects to home

## 🚀 Getting Started

1. **Install dependencies**: `npm install`
2. **Set environment**: Copy `.env.example` to `.env`
3. **Start dev server**: `npm run dev`
4. **Open browser**: Navigate to `http://localhost:5173`
5. **Select role**: Choose Customer, Driver, or Admin
6. **Explore dashboard**: Test features and interactions

## 📦 Production Build

```bash
# Build for production
npm run build

# Preview production build
npm run preview

# Deploy dist/ folder to hosting service
```

## 🔧 Customization Guide

### Adding New Dashboard Page
1. Create file in `src/pages/[role]/NewPage.jsx`
2. Add route in `App.jsx`
3. Add sidebar item in dashboard file
4. Import necessary components

### Adding New Component
1. Create file in `src/components/common/NewComponent.jsx`
2. Export from `src/components/common/index.js`
3. Use in pages: `import { NewComponent } from '../components/common'`

### Adding New API Endpoint
1. Open `src/services/api.js`
2. Add function to appropriate category or create new one
3. Use in components: `import { apiCategory } from '../services/api'`

### Modifying Theme
1. Open `tailwind.config.js`
2. Modify `theme.extend.colors`
3. Update component color classes as needed

## 🐛 Troubleshooting

### Common Issues

**Issue**: Module not found errors
**Solution**: Run `npm install` to ensure all dependencies are installed

**Issue**: Blank page on dashboard
**Solution**: Check browser console for errors, verify authentication state

**Issue**: Styles not applying
**Solution**: Ensure Tailwind directives are in `index.css` and file is imported

**Issue**: API calls failing
**Solution**: Check `.env` file exists and has correct `VITE_API_URL`

## 📈 Performance Optimization

- Lazy loading routes with React.lazy()
- Code splitting by dashboard
- Image optimization
- CSS purging with Tailwind
- Tree shaking unused code
- Memoization with useMemo/useCallback

## 🔮 Future Enhancements

- [ ] Real-time updates with WebSockets
- [ ] Map integration (Google Maps/Mapbox)
- [ ] Payment gateway integration
- [ ] Push notifications
- [ ] Multi-language support (i18n)
- [ ] Dark mode toggle
- [ ] Advanced analytics charts
- [ ] Driver location tracking
- [ ] In-app chat
- [ ] Rating & review system

## 📞 Support

For questions or issues:
1. Check this documentation
2. Review component code comments
3. Check console for error messages
4. Review network tab for API issues

---

**Built with**: React 18 + Vite 8 + Tailwind CSS 3 + Zustand + Framer Motion + Lucide React
