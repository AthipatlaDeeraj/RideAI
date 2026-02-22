import { useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { useNavigate, Link } from 'react-router-dom';
import { Eye, EyeOff, Phone, Lock, User, Car, Camera, FileText, Upload, CheckCircle, XCircle, AlertCircle, HelpCircle } from 'lucide-react';
import { authAPI, ocrAPI } from '../services/api';
import { Card } from '../components/common/Card';
import { Button } from '../components/common/Button';

export const SignupDriver = () => {
  const navigate = useNavigate();
  const [showPassword, setShowPassword] = useState(false);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [profilePhoto, setProfilePhoto] = useState(null);
  const [photoPreview, setPhotoPreview] = useState(null);
  
  // License verification states
  const [licensePhoto, setLicensePhoto] = useState(null);
  const [licensePreview, setLicensePreview] = useState(null);
  const [verificationStep, setVerificationStep] = useState('signup'); // 'signup', 'uploading', 'verifying', 'success', 'failed'
  const [verificationResult, setVerificationResult] = useState(null);
  const [driverId, setDriverId] = useState(null);
  const [showExplanation, setShowExplanation] = useState(false);
  
  const [formData, setFormData] = useState({
    name: '',
    phone: '',
    password: '',
    confirmPassword: '',
    driving_license: '',
    vehicle_number: '',
    vehicle_type: 'sedan'
  });

  const handlePhotoChange = (e) => {
    const file = e.target.files[0];
    if (file) {
      if (file.size > 5 * 1024 * 1024) { // 5MB limit
        setError('Photo size should be less than 5MB');
        return;
      }
      setProfilePhoto(file);
      setPhotoPreview(URL.createObjectURL(file));
      setError('');
    }
  };

  const handleLicenseChange = (e) => {
    const file = e.target.files[0];
    if (file) {
      if (file.size > 5 * 1024 * 1024) { // 5MB limit
        setError('License image size should be less than 5MB');
        return;
      }
      setLicensePhoto(file);
      setLicensePreview(URL.createObjectURL(file));
      setError('');
    }
  };

  // Upload license to OCR verification service
  const uploadLicenseForVerification = async (driverId, driverName) => {
    try {
      setVerificationStep('uploading');
      
      await ocrAPI.uploadLicense(driverId, driverName, licensePhoto);
      
      setVerificationStep('verifying');
      
      // Poll for verification status
      await pollVerificationStatus(driverId);
      
    } catch (err) {
      console.error('License upload error:', err);
      setVerificationStep('failed');
      setVerificationResult({
        ocr_status: 'failed',
        ocr_reason: 'Failed to upload license. Please try again.',
        ocr_ai_message: 'Unable to connect to verification service. Please check your connection and try again.'
      });
    }
  };

  // Poll the OCR service for verification status
  const pollVerificationStatus = async (driverId) => {
    let attempts = 0;
    const maxAttempts = 30; // 30 seconds max
    
    const checkStatus = async () => {
      try {
        const data = await ocrAPI.getVerificationStatus(driverId);
        
        if (data.ocr_status === 'verified' || data.ocr_status === 'failed') {
          // Sync OCR status to main backend database
          try {
            await ocrAPI.syncOCRStatus(driverId);
            console.log('✅ OCR status synced to database');
          } catch (syncErr) {
            console.error('⚠️ Failed to sync OCR status to database:', syncErr);
            // Continue anyway - user can still see the result
          }
          
          if (data.ocr_status === 'verified') {
            setVerificationStep('success');
            setVerificationResult(data);
            return true;
          } else {
            setVerificationStep('failed');
            setVerificationResult(data);
            return true;
          }
        }
        
        // Still processing
        attempts++;
        if (attempts < maxAttempts) {
          setTimeout(checkStatus, 1000); // Check again after 1 second
        } else {
          setVerificationStep('failed');
          setVerificationResult({
            ocr_status: 'failed',
            ocr_reason: 'Verification timeout',
            ocr_ai_message: 'The verification process is taking longer than expected. Please try uploading again or contact support.'
          });
        }
      } catch (err) {
        console.error('Status check error:', err);
        setVerificationStep('failed');
        setVerificationResult({
          ocr_status: 'failed',
          ocr_reason: 'Status check failed',
          ocr_ai_message: 'Unable to check verification status. Please try again or contact support.'
        });
      }
    };
    
    await checkStatus();
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');

    // Validate passwords match
    if (formData.password !== formData.confirmPassword) {
      setError('Passwords do not match');
      return;
    }

    // Validate phone format
    if (!formData.phone.startsWith('+91') || formData.phone.length < 13) {
      setError('Please enter a valid Indian phone number (e.g., +919999999999)');
      return;
    }

    // Validate profile photo
    if (!profilePhoto) {
      setError('Please upload a profile photo');
      return;
    }

    // Validate license photo
    if (!licensePhoto) {
      setError('Please upload your driving license photo');
      return;
    }

    setLoading(true);

    try {
      // Create FormData for multipart request
      const formDataToSend = new FormData();
      formDataToSend.append('name', formData.name);
      formDataToSend.append('phone', formData.phone);
      formDataToSend.append('password', formData.password);
      formDataToSend.append('driving_license', formData.driving_license);
      formDataToSend.append('vehicle_number', formData.vehicle_number);
      formDataToSend.append('vehicle_type', formData.vehicle_type);
      formDataToSend.append('profile_photo', profilePhoto);

      const response = await authAPI.signupDriver(formDataToSend);
      
      // Extract driver ID from response
      const newDriverId = response.data.user?.id || response.data.id;
      setDriverId(newDriverId);
      
      // Now upload license for OCR verification
      await uploadLicenseForVerification(newDriverId, formData.name);
      
    } catch (err) {
      console.error('Signup error:', err);
      
      // Handle different error response formats
      let errorMessage = 'Signup failed. Please try again.';
      
      if (err.response?.data?.detail) {
        if (Array.isArray(err.response.data.detail)) {
          // FastAPI validation errors
          errorMessage = err.response.data.detail.map(error => {
            const field = error.loc?.[error.loc.length - 1] || 'field';
            return `${field}: ${error.msg || error.message || 'Invalid value'}`;
          }).join(', ');
        } else if (typeof err.response.data.detail === 'string') {
          errorMessage = err.response.data.detail;
        }
      }
      
      // Show specific error for duplicate phone number
      if (errorMessage.includes('already registered') || errorMessage.includes('already exists')) {
        errorMessage = 'This phone number is already registered. Please login or use a different number.';
      }
      
      setError(errorMessage);
      setLoading(false);
    }
  };

  const handleChange = (e) => {
    setFormData({ ...formData, [e.target.name]: e.target.value });
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-green-50 via-white to-blue-50 flex items-center justify-center p-6">
      <motion.div
        initial={{ y: 50, opacity: 0 }}
        animate={{ y: 0, opacity: 1 }}
        transition={{ duration: 0.5 }}
        className="w-full max-w-2xl"
      >
        <div className="text-center mb-8">
          <motion.h1 
            initial={{ scale: 0.5 }}
            animate={{ scale: 1 }}
            className="text-4xl font-bold bg-gradient-to-r from-green-600 to-blue-600 bg-clip-text text-transparent mb-2"
          >
            Join as Driver
          </motion.h1>
          <p className="text-gray-600">Start earning with us today</p>
        </div>

        <Card className="p-8">
          {/* Show verification status if in progress or completed */}
          {verificationStep !== 'signup' && (
            <AnimatePresence>
              <motion.div
                initial={{ opacity: 0, scale: 0.9 }}
                animate={{ opacity: 1, scale: 1 }}
                exit={{ opacity: 0, scale: 0.9 }}
                className="mb-6"
              >
                {/* Uploading State */}
                {verificationStep === 'uploading' && (
                  <div className="p-6 bg-blue-50 border border-blue-200 rounded-lg">
                    <div className="flex items-center space-x-3">
                      <Upload className="text-blue-600 animate-bounce" size={24} />
                      <div>
                        <h3 className="font-semibold text-blue-900">Uploading License...</h3>
                        <p className="text-sm text-blue-700">Please wait while we upload your driving license</p>
                      </div>
                    </div>
                  </div>
                )}

                {/* Verifying State */}
                {verificationStep === 'verifying' && (
                  <div className="p-6 bg-yellow-50 border border-yellow-200 rounded-lg">
                    <div className="flex items-center space-x-3">
                      <AlertCircle className="text-yellow-600 animate-spin" size={24} />
                      <div>
                        <h3 className="font-semibold text-yellow-900">Verifying License...</h3>
                        <p className="text-sm text-yellow-700">Our AI is analyzing your driving license. This may take a few seconds.</p>
                      </div>
                    </div>
                  </div>
                )}

                {/* Success State */}
                {verificationStep === 'success' && (
                  <div className="p-6 bg-green-50 border border-green-200 rounded-lg">
                    <div className="flex items-center space-x-3 mb-4">
                      <CheckCircle className="text-green-600" size={32} />
                      <div>
                        <h3 className="font-semibold text-green-900 text-lg">License Verified Successfully!</h3>
                        <p className="text-sm text-green-700">Your driving license has been verified by our AI system.</p>
                      </div>
                    </div>
                    
                    {verificationResult?.ocr_ai_message && (
                      <div className="mt-3 p-4 bg-white rounded-lg border border-green-100">
                        <p className="text-sm text-gray-700 italic">
                          "{verificationResult.ocr_ai_message}"
                        </p>
                      </div>
                    )}
                    
                    <Button
                      onClick={() => navigate('/login')}
                      className="mt-4 w-full bg-green-600 hover:bg-green-700"
                    >
                      Proceed to Login
                    </Button>
                  </div>
                )}

                {/* Failed State */}
                {verificationStep === 'failed' && (
                  <div className="p-6 bg-red-50 border border-red-200 rounded-lg">
                    <div className="flex items-center space-x-3 mb-4">
                      <XCircle className="text-red-600" size={32} />
                      <div className="flex-1">
                        <h3 className="font-semibold text-red-900 text-lg">License Verification Failed</h3>
                        <p className="text-sm text-red-700 mt-1">
                          {verificationResult?.ocr_reason || 'Unable to verify your driving license'}
                        </p>
                      </div>
                    </div>
                    
                    {/* Explain Button */}
                    <button
                      onClick={() => setShowExplanation(!showExplanation)}
                      className="flex items-center space-x-2 px-4 py-2 bg-white border border-red-200 rounded-lg hover:bg-red-50 transition-colors mb-3"
                    >
                      <HelpCircle size={18} className="text-red-600" />
                      <span className="text-sm font-medium text-red-900">
                        {showExplanation ? 'Hide Explanation' : 'Why did this fail? (Click to Explain)'}
                      </span>
                    </button>
                    
                    {/* AI Explanation */}
                    <AnimatePresence>
                      {showExplanation && verificationResult?.ocr_ai_message && (
                        <motion.div
                          initial={{ opacity: 0, height: 0 }}
                          animate={{ opacity: 1, height: 'auto' }}
                          exit={{ opacity: 0, height: 0 }}
                          className="mb-4 p-4 bg-white rounded-lg border border-red-100"
                        >
                          <p className="text-sm font-semibold text-gray-700 mb-2">AI Explanation:</p>
                          <p className="text-sm text-gray-600 italic leading-relaxed">
                            "{verificationResult.ocr_ai_message}"
                          </p>
                        </motion.div>
                      )}
                    </AnimatePresence>
                    
                    {/* Retry Button */}
                    <div className="flex gap-3">
                      <Button
                        onClick={() => {
                          setVerificationStep('signup');
                          setVerificationResult(null);
                          setShowExplanation(false);
                          setLicensePhoto(null);
                          setLicensePreview(null);
                        }}
                        className="flex-1 bg-red-600 hover:bg-red-700"
                      >
                        Upload Different License
                      </Button>
                      
                      <Button
                        onClick={() => navigate('/login')}
                        className="flex-1 bg-gray-600 hover:bg-gray-700"
                      >
                        Skip for Now
                      </Button>
                    </div>
                    
                    <p className="mt-3 text-xs text-red-600 text-center">
                      Note: You won't be able to login until your license is verified
                    </p>
                  </div>
                )}
              </motion.div>
            </AnimatePresence>
          )}

          {/* Show signup form only if not in verification process */}
          {verificationStep === 'signup' && (
            <form onSubmit={handleSubmit} className="space-y-6">
            {/* Profile Photo */}
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Profile Photo *
              </label>
              <div className="flex items-center space-x-4">
                <div className="flex-shrink-0">
                  {photoPreview ? (
                    <img 
                      src={photoPreview} 
                      alt="Preview" 
                      className="w-24 h-24 rounded-full object-cover border-2 border-gray-300"
                    />
                  ) : (
                    <div className="w-24 h-24 rounded-full bg-gray-100 flex items-center justify-center border-2 border-dashed border-gray-300">
                      <Camera className="text-gray-400" size={32} />
                    </div>
                  )}
                </div>
                <div className="flex-1">
                  <input
                    type="file"
                    id="profile_photo"
                    accept="image/*"
                    onChange={handlePhotoChange}
                    className="hidden"
                  />
                  <label
                    htmlFor="profile_photo"
                    className="cursor-pointer inline-block px-4 py-2 bg-blue-50 text-blue-700 rounded-lg hover:bg-blue-100 transition-colors"
                  >
                    Choose Photo
                  </label>
                  <p className="mt-2 text-xs text-gray-500">
                    JPG, PNG or GIF. Max size 5MB
                  </p>
                </div>
              </div>
            </div>

            {/* Driving License Photo */}
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Driving License Photo * <span className="text-red-500">(Required for AI Verification)</span>
              </label>
              <div className="flex items-center space-x-4">
                <div className="flex-shrink-0">
                  {licensePreview ? (
                    <img 
                      src={licensePreview} 
                      alt="License Preview" 
                      className="w-32 h-24 object-cover border-2 border-green-300 rounded-lg"
                    />
                  ) : (
                    <div className="w-32 h-24 bg-gray-100 flex items-center justify-center border-2 border-dashed border-gray-300 rounded-lg">
                      <FileText className="text-gray-400" size={32} />
                    </div>
                  )}
                </div>
                <div className="flex-1">
                  <input
                    type="file"
                    id="license_photo"
                    accept="image/*"
                    onChange={handleLicenseChange}
                    className="hidden"
                  />
                  <label
                    htmlFor="license_photo"
                    className="cursor-pointer inline-block px-4 py-2 bg-green-50 text-green-700 rounded-lg hover:bg-green-100 transition-colors"
                  >
                    Upload License
                  </label>
                  <p className="mt-2 text-xs text-gray-500">
                    Clear photo of your driving license. Max size 5MB
                  </p>
                  <p className="mt-1 text-xs text-green-600 font-medium">
                    ✓ Will be verified instantly by AI
                  </p>
                </div>
              </div>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
              {/* Name */}
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Full Name *
                </label>
                <div className="relative">
                  <User className="absolute left-3 top-1/2 transform -translate-y-1/2 text-gray-400" size={20} />
                  <input
                    type="text"
                    name="name"
                    value={formData.name}
                    onChange={handleChange}
                    placeholder="John Doe"
                    required
                    className="w-full pl-10 pr-4 py-3 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-green-500"
                  />
                </div>
              </div>

              {/* Phone Number */}
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Phone Number *
                </label>
                <div className="relative">
                  <Phone className="absolute left-3 top-1/2 transform -translate-y-1/2 text-gray-400" size={20} />
                  <input
                    type="tel"
                    name="phone"
                    value={formData.phone}
                    onChange={handleChange}
                    placeholder="+919999999999"
                    required
                    className="w-full pl-10 pr-4 py-3 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-green-500"
                  />
                </div>
              </div>

              {/* Driving License */}
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Driving License Number *
                </label>
                <div className="relative">
                  <FileText className="absolute left-3 top-1/2 transform -translate-y-1/2 text-gray-400" size={20} />
                  <input
                    type="text"
                    name="driving_license"
                    value={formData.driving_license}
                    onChange={handleChange}
                    placeholder="DL1234567890"
                    required
                    className="w-full pl-10 pr-4 py-3 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-green-500"
                  />
                </div>
              </div>

              {/* Vehicle Number */}
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Vehicle Registration Number *
                </label>
                <div className="relative">
                  <Car className="absolute left-3 top-1/2 transform -translate-y-1/2 text-gray-400" size={20} />
                  <input
                    type="text"
                    name="vehicle_number"
                    value={formData.vehicle_number}
                    onChange={handleChange}
                    placeholder="DL01AB1234"
                    required
                    className="w-full pl-10 pr-4 py-3 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-green-500"
                  />
                </div>
              </div>

              {/* Vehicle Type */}
              <div className="md:col-span-2">
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Vehicle Type *
                </label>
                <select
                  name="vehicle_type"
                  value={formData.vehicle_type}
                  onChange={handleChange}
                  required
                  className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-green-500"
                >
                  <option value="sedan">Sedan</option>
                  <option value="suv">SUV</option>
                  <option value="hatchback">Hatchback</option>
                  <option value="auto">Auto Rickshaw</option>
                  <option value="bike">Motorcycle</option>
                </select>
              </div>

              {/* Password */}
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Password *
                </label>
                <div className="relative">
                  <Lock className="absolute left-3 top-1/2 transform -translate-y-1/2 text-gray-400" size={20} />
                  <input
                    type={showPassword ? 'text' : 'password'}
                    name="password"
                    value={formData.password}
                    onChange={handleChange}
                    placeholder="Create a password"
                    required
                    minLength={6}
                    className="w-full pl-10 pr-12 py-3 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-green-500"
                  />
                  <button
                    type="button"
                    onClick={() => setShowPassword(!showPassword)}
                    className="absolute right-3 top-1/2 transform -translate-y-1/2 text-gray-400 hover:text-gray-600"
                  >
                    {showPassword ? <EyeOff size={20} /> : <Eye size={20} />}
                  </button>
                </div>
              </div>

              {/* Confirm Password */}
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Confirm Password *
                </label>
                <div className="relative">
                  <Lock className="absolute left-3 top-1/2 transform -translate-y-1/2 text-gray-400" size={20} />
                  <input
                    type={showPassword ? 'text' : 'password'}
                    name="confirmPassword"
                    value={formData.confirmPassword}
                    onChange={handleChange}
                    placeholder="Confirm your password"
                    required
                    minLength={6}
                    className="w-full pl-10 pr-4 py-3 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-green-500"
                  />
                </div>
              </div>
            </div>

            {/* Error Message */}
            {error && (
              <motion.div
                initial={{ opacity: 0, y: -10 }}
                animate={{ opacity: 1, y: 0 }}
                className="p-3 bg-red-50 border border-red-200 rounded-lg text-red-600 text-sm"
              >
                {typeof error === 'string' ? error : 'An error occurred. Please try again.'}
              </motion.div>
            )}

            {/* Verification Note */}
            <div className="p-4 bg-blue-50 border border-blue-200 rounded-lg">
              <p className="text-sm text-blue-800">
                <strong>📋 Verification Process:</strong>
              </p>
              <ul className="mt-2 text-xs text-blue-700 space-y-1 ml-4 list-disc">
                <li>Your driving license will be instantly verified by our AI system</li>
                <li>Account activation happens immediately after successful verification</li>
                <li>You can login and start accepting rides once verified</li>
              </ul>
            </div>

            {/* Submit Button */}
            <Button
              type="submit"
              className="w-full py-3 bg-green-600 hover:bg-green-700"
              disabled={loading}
            >
              {loading ? 'Creating Account & Verifying License...' : 'Sign Up & Verify License'}
            </Button>
          </form>
          )}

          {/* Sign In Link - Always visible */}
          {verificationStep === 'signup' && (
            <>
              <div className="mt-6 text-center text-sm">
                <span className="text-gray-600">Already have an account? </span>
                <Link to="/login" className="text-green-600 hover:underline font-medium">
                  Sign In
                </Link>
              </div>

              {/* Back to Home */}
              <div className="mt-4 text-center">
                <Link to="/" className="text-sm text-gray-500 hover:underline">
                  Back to Home
                </Link>
              </div>
            </>
          )}
        </Card>
      </motion.div>
    </div>
  );
};
