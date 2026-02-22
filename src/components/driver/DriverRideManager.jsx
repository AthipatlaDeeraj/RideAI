import React, { useState, useEffect } from 'react';
import { Card } from '../common/Card';
import { Button } from '../common/Button';
import { useAuthStore } from '../../store/authStore';
import { Navigation, Clock, MapPin, DollarSign, CheckCircle, X, Phone } from 'lucide-react';

// Mock ride request data
const mockRideRequests = [
  {
    id: "ride_12345",
    pickup_location: {
      address: "Koramangala 5th Block, Bangalore",
      coordinates: [77.6309, 12.9279]
    },
    dropoff_location: {
      address: "Indiranagar Metro Station, Bangalore",
      coordinates: [77.6413, 12.9784]
    },
    customer_name: "Priya Sharma",
    estimated_fare: 150,
    distance_km: 4.2,
    estimated_duration: 15,
    expires_at: Date.now() + 25000 // 25 seconds from now
  }
];

const RideStatus = {
  DRIVER_ASSIGNED: "driver_assigned",
  IN_PROGRESS: "in_progress",
  COMPLETED: "completed"
};

export const DriverRideManager = () => {
  const { user } = useAuthStore();
  const [isOnline, setIsOnline] = useState(true);
  const [rideRequests, setRideRequests] = useState([]);  // Start with empty array, fetch real data
  const [activeRide, setActiveRide] = useState(null);
  const [loading, setLoading] = useState(false);
  const [otpInput, setOtpInput] = useState('');
  const [otpValidated, setOtpValidated] = useState(false);
  const [otpError, setOtpError] = useState('');

  // Fetch real ride requests from backend
  useEffect(() => {
    if (!isOnline) return;

    const fetchAvailableRides = async () => {
      try {
        const response = await fetch('http://localhost:9000/api/v1/driver/rides/available/demo');
        if (response.ok) {
          const data = await response.json();
          console.log('Available rides:', data);
          
          // Transform backend data to match frontend format
          const transformedRides = data.rides?.map(ride => ({
            id: ride.id,
            pickup_location: ride.pickup_location,
            dropoff_location: ride.dropoff_location,
            customer_name: "Customer", // Backend doesn't include customer name in available rides
            estimated_fare: ride.fare || ride.estimated_fare || 150,
            distance_km: ride.distance_km || 5.0,
            estimated_duration: ride.estimated_duration_min || 15,
            expires_at: Date.now() + 60000 // 1 minute to accept
          })) || [];
          
          setRideRequests(transformedRides);
        }
      } catch (error) {
        console.error('Failed to fetch available rides:', error);
      }
    };

    // Initial fetch
    fetchAvailableRides();

    // Poll for new rides every 5 seconds
    const interval = setInterval(fetchAvailableRides, 5000);

    return () => clearInterval(interval);
  }, [isOnline]);

  const handleToggleOnline = () => {
    setIsOnline(!isOnline);
    if (!isOnline) {
      // Clear requests when going offline
      setRideRequests([]);
    }
  };

  const handleAcceptRide = async (rideId) => {
    setLoading(true);
    try {
      // Call backend API to accept the ride
      const response = await fetch(`http://localhost:9000/api/v1/driver/rides/${rideId}/accept/demo`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        }
      });
      
      if (response.ok) {
        const result = await response.json();
        console.log('Ride accepted:', result);
        
        // Find the original request to get more details
        const acceptedRequest = rideRequests.find(req => req.id === rideId);
        
        // Set the active ride with backend data combined with request data
        setActiveRide({
          id: result.ride.id,
          status: result.ride.status,
          customer_id: result.ride.customer_id,
          driver_id: result.ride.driver_id,
          pickup_location: acceptedRequest?.pickup_location || {
            address: "Pickup Location",
          },
          dropoff_location: acceptedRequest?.dropoff_location || {
            address: "Drop-off Location",  
          },
          customer_info: {
            name: acceptedRequest?.customer_name || "Customer",
            phone: "+919876543210",
            rating: "4.5"
          },
          fare: acceptedRequest?.estimated_fare || 150,
          estimated_fare: acceptedRequest?.estimated_fare || 150
        });
        
        // Reset OTP validation state
        setOtpInput('');
        setOtpValidated(false);
        setOtpError('');
        
        // Remove all ride requests
        setRideRequests([]);
        
        alert('Ride accepted! Ask customer for their OTP to verify pickup.');
      } else {
        throw new Error('Failed to accept ride');
      }
    } catch (error) {
      console.error('Failed to accept ride:', error);
      alert('Failed to accept ride. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  const handleRejectRide = (rideId) => {
    setRideRequests(prev => prev.filter(req => req.id !== rideId));
  };

  const validateOtp = async () => {
    if (otpInput.length !== 4) {
      setOtpError('Please enter a 4-digit OTP');
      return;
    }

    setLoading(true);
    setOtpError('');
    
    try {
      const response = await fetch(`http://localhost:9000/api/v1/driver/rides/${activeRide.id}/verify-otp`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ otp: otpInput })
      });
      
      const result = await response.json();
      
      if (result.valid) {
        setOtpValidated(true);
        setOtpError('');
        alert('✅ OTP verified successfully! You can now start the trip.');
      } else {
        setOtpError(result.message || 'Invalid OTP. Please try again.');
      }
    } catch (error) {
      console.error('OTP validation failed:', error);
      setOtpError('Failed to validate OTP. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  const handleStartRide = async () => {
    if (!otpValidated) {
      setOtpError('Please verify OTP before starting the ride');
      return;
    }

    setLoading(true);
    try {
      // Simulate OTP verification and ride start
      await new Promise(resolve => setTimeout(resolve, 1000));
      setActiveRide(prev => ({
        ...prev,
        status: RideStatus.IN_PROGRESS,
        started_at: new Date()
      }));
    } catch (error) {
      console.error('Failed to start ride:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleCompleteRide = async () => {
    setLoading(true);
    try {
      // Simulate ride completion
      await new Promise(resolve => setTimeout(resolve, 1000));
      setActiveRide(prev => ({
        ...prev,
        status: RideStatus.COMPLETED
      }));
      
      // Clear active ride after 3 seconds
      setTimeout(() => setActiveRide(null), 3000);
    } catch (error) {
      console.error('Failed to complete ride:', error);
    } finally {
      setLoading(false);
    }
  };

  const renderRideRequest = (request) => {
    const timeLeft = Math.max(0, Math.floor((request.expires_at - Date.now()) / 1000));

    return (
      <Card key={request.id} className="p-4 border-l-4 border-l-blue-500">
        <div className="flex justify-between items-start mb-3">
          <div>
            <h4 className="font-semibold text-lg">New Ride Request</h4>
            <p className="text-gray-600">Customer: {request.customer_name}</p>
          </div>
          <div className="text-right">
            <p className="text-xl font-bold text-green-600">₹{request.estimated_fare}</p>
            <p className="text-sm text-red-500">Expires in {timeLeft}s</p>
          </div>
        </div>

        <div className="space-y-2 mb-4">
          <div className="flex items-start space-x-2">
            <div className="w-3 h-3 bg-green-500 rounded-full mt-2"></div>
            <div>
              <p className="font-medium text-sm">Pickup</p>
              <p className="text-gray-600 text-sm">{request.pickup_location.address}</p>
            </div>
          </div>
          
          <div className="flex items-start space-x-2">
            <div className="w-3 h-3 bg-red-500 rounded-full mt-2"></div>
            <div>
              <p className="font-medium text-sm">Drop-off</p>
              <p className="text-gray-600 text-sm">{request.dropoff_location.address}</p>
            </div>
          </div>
        </div>

        <div className="flex justify-between items-center mb-4 text-sm text-gray-600">
          <span className="flex items-center space-x-1">
            <Navigation size={14} />
            <span>{request.distance_km} km</span>
          </span>
          <span className="flex items-center space-x-1">
            <Clock size={14} />
            <span>{request.estimated_duration} min</span>
          </span>
        </div>

        <div className="flex space-x-2">
          <Button 
            onClick={() => handleAcceptRide(request.id)}
            disabled={loading}
            className="flex-1 bg-green-600 hover:bg-green-700"
          >
            <CheckCircle size={16} className="mr-1" />
            Accept
          </Button>
          <Button 
            variant="outline" 
            onClick={() => handleRejectRide(request.id)}
            className="border-red-300 text-red-600 hover:bg-red-50"
          >
            <X size={16} />
          </Button>
        </div>
      </Card>
    );
  };

  const renderActiveRide = () => {
    if (!activeRide) return null;

    return (
      <Card className="p-6 border-l-4 border-l-green-500">
        <div className="flex justify-between items-start mb-4">
          <div>
            <h3 className="text-xl font-semibold">Active Ride</h3>
            <p className="text-gray-600">Status: {activeRide.status.replace('_', ' ').toUpperCase()}</p>
          </div>
          <div className="text-right">
            <p className="text-2xl font-bold text-green-600">₹{activeRide.fare}</p>
            <p className="text-sm text-gray-600">{activeRide.distance_km} km</p>
          </div>
        </div>

        {/* Customer Info */}
        <div className="mb-4 p-3 bg-blue-50 rounded-lg">
          <div className="flex justify-between items-center">
            <div>
              <p className="font-medium">{activeRide.customer_info.name}</p>
              <p className="text-sm text-gray-600">Rating: {activeRide.customer_info.rating} ⭐</p>
            </div>
            <Button variant="outline" size="sm">
              <Phone size={16} className="mr-1" />
              Call Customer
            </Button>
          </div>
        </div>

        {/* Trip Details */}
        <div className="space-y-3 mb-4">
          <div className="flex items-start space-x-3">
            <div className="w-3 h-3 bg-green-500 rounded-full mt-2"></div>
            <div>
              <p className="font-medium">Pickup Location</p>
              <p className="text-gray-600">{activeRide.pickup_location.address}</p>
            </div>
          </div>
          
          <div className="flex items-start space-x-3">
            <div className="w-3 h-3 bg-red-500 rounded-full mt-2"></div>
            <div>
              <p className="font-medium">Drop-off Location</p>
              <p className="text-gray-600">{activeRide.dropoff_location.address}</p>
            </div>
          </div>
        </div>

        {/* OTP Validation */}
        {activeRide.status === RideStatus.DRIVER_ASSIGNED && !otpValidated && (
          <div className="mb-4 p-4 bg-blue-50 border border-blue-200 rounded-lg">
            <h4 className="text-lg font-semibold text-blue-800 mb-3">Enter Customer OTP</h4>
            <p className="text-sm text-blue-600 mb-3">
              Ask the customer for their 4-digit OTP to verify pickup
            </p>
            <div className="flex space-x-2">
              <input
                type="text"
                maxLength="4"
                placeholder="Enter 4-digit OTP"
                value={otpInput}
                onChange={(e) => setOtpInput(e.target.value.replace(/\D/g, ''))}
                className="flex-1 px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
              />
              <Button 
                onClick={validateOtp}
                disabled={loading || otpInput.length !== 4}
                className="bg-blue-600 hover:bg-blue-700 whitespace-nowrap"
              >
                Verify OTP
              </Button>
            </div>
            {otpError && (
              <p className="text-red-600 text-sm mt-2">{otpError}</p>
            )}
          </div>
        )}

        {/* OTP Verified */}
        {activeRide.status === RideStatus.DRIVER_ASSIGNED && otpValidated && (
          <div className="mb-4 p-4 bg-green-50 border border-green-200 rounded-lg">
            <div className="flex items-center space-x-2">
              <CheckCircle className="text-green-600" size={20} />
              <p className="text-green-800 font-semibold">OTP Verified ✅</p>
            </div>
            <p className="text-green-600 text-sm mt-1">
              Customer pickup confirmed. You can now start the trip.
            </p>
          </div>
        )}

        {/* Action Buttons */}
        <div className="flex space-x-2">
          {activeRide.status === RideStatus.DRIVER_ASSIGNED && (
            <Button 
              onClick={handleStartRide}
              disabled={loading || !otpValidated}
              className={`flex-1 ${otpValidated ? 'bg-green-600 hover:bg-green-700' : 'bg-gray-400 cursor-not-allowed'}`}
            >
              {otpValidated ? 'Start Ride' : 'Verify OTP First'}
            </Button>
          )}
          
          {activeRide.status === RideStatus.IN_PROGRESS && (
            <Button 
              onClick={handleCompleteRide}
              disabled={loading}
              className="flex-1 bg-green-600 hover:bg-green-700"
            >
              Complete Ride
            </Button>
          )}

          {activeRide.status === RideStatus.COMPLETED && (
            <div className="flex-1 text-center py-3 text-green-600 font-semibold">
              ✅ Ride Completed Successfully!
            </div>
          )}
        </div>
      </Card>
    );
  };

  return (
    <div className="max-w-2xl mx-auto space-y-6">
      {/* Driver Status */}
      <Card className="p-4">
        <div className="flex justify-between items-center">
          <div>
            <h2 className="text-xl font-semibold">Driver Dashboard</h2>
            <p className="text-gray-600">Welcome back, {user?.name || 'Driver'}!</p>
          </div>
          <div className="flex items-center space-x-2">
            <span className={`text-sm font-medium ${
              isOnline ? 'text-green-600' : 'text-gray-600'
            }`}>
              {isOnline ? 'Online' : 'Offline'}
            </span>
            <button
              onClick={handleToggleOnline}
              className={`w-12 h-6 rounded-full flex items-center transition-colors ${
                isOnline ? 'bg-green-500' : 'bg-gray-300'
              }`}
            >
              <div className={`w-4 h-4 bg-white rounded-full transition-transform ${
                isOnline ? 'translate-x-7' : 'translate-x-1'
              }`} />
            </button>
          </div>
        </div>
      </Card>

      {/* Active Ride */}
      {activeRide && renderActiveRide()}

      {/* Ride Requests */}
      {isOnline && !activeRide && (
        <div>
          <h3 className="text-lg font-semibold mb-4">
            Ride Requests {rideRequests.length > 0 && `(${rideRequests.length})`}
          </h3>
          
          {rideRequests.length === 0 ? (
            <Card className="p-8 text-center">
              <div className="text-gray-400 mb-2">
                <Navigation size={48} className="mx-auto mb-4" />
              </div>
              <p className="text-gray-600">No ride requests available</p>
              <p className="text-sm text-gray-500 mt-1">Stay online to receive ride requests</p>
            </Card>
          ) : (
            <div className="space-y-4">
              {rideRequests.map(renderRideRequest)}
            </div>
          )}
        </div>
      )}

      {/* Offline Message */}
      {!isOnline && (
        <Card className="p-8 text-center">
          <div className="text-gray-400 mb-4">
            <Clock size={48} className="mx-auto" />
          </div>
          <h3 className="text-lg font-semibold text-gray-700 mb-2">You're Offline</h3>
          <p className="text-gray-600 mb-4">
            Turn on your status to start receiving ride requests
          </p>
          <Button onClick={handleToggleOnline}>
            Go Online
          </Button>
        </Card>
      )}
    </div>
  );
};