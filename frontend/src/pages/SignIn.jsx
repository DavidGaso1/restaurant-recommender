import React, { useState } from 'react';
import { useNavigate, Link } from 'react-router-dom';
import { Mail, Lock, Phone, Apple, Chrome, Loader2 } from 'lucide-react';
// FIX: Changed '../store' to './store' to resolve compilation error.
import { useAuthStore } from '@/store';
import axios from 'axios';

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

const SignIn = () => {
  const navigate = useNavigate();
  const { login, googleLogin, appleLogin, sendOTP, verifyOTP, isLoading } = useAuthStore();
  
  const [authMethod, setAuthMethod] = useState('email'); // 'email' or 'phone'
  const [formData, setFormData] = useState({
    email: '',
    password: '',
    phone: '',
    otp: ''
  });
  const [otpSent, setOtpSent] = useState(false);
  const [error, setError] = useState('');

  const handleChange = (e) => {
    setFormData({ ...formData, [e.target.name]: e.target.value });
    setError('');
  };

  const handleEmailLogin = async (e) => {
    e.preventDefault();
    if (!formData.email || !formData.password) {
      setError('Please fill in all fields');
      return;
    }

    try {
      await login(formData.email, formData.password);
      
      // Check onboarding status
      const user = useAuthStore.getState().user;
      const onboardingResponse = await axios.get(`${API_URL}/api/onboarding/status/${user.id}`);
      if (onboardingResponse.data.onboarding_completed) {
        navigate('/dashboard');
      } else {
        navigate('/onboarding');
      }
    } catch (err) {
      // The store handles setting the error state globally, but we catch it here for local display
      setError(err.message || 'Login failed. Please check your credentials.');
    }
  };

  const handleSocialLogin = async (provider) => {
    setError('');
    try {
      if (provider === 'google') {
        await googleLogin();
      } else if (provider === 'apple') {
        await appleLogin();
      }
      
      // Check onboarding status and redirect accordingly
      const onboardingResponse = await axios.get(`${API_URL}/api/onboarding/status/${user.id}`);
      if (onboardingResponse.data.onboarding_completed) {
        navigate('/dashboard');
      } else {
        navigate('/onboarding');
      }
    } catch (err) {
      setError(err.message || `Failed to sign in with ${provider}.`);
    }
  };


  const handlePhoneSubmit = async (e) => {
    e.preventDefault();
    setError('');
    
    try {
      if (!otpSent) {
        if (!formData.phone || formData.phone.length < 10) {
          setError('Please enter a valid phone number');
          return;
        }
        await sendOTP(formData.phone);
        setOtpSent(true);
        // Clear OTP field for new input
        setFormData(prev => ({ ...prev, otp: '' }));
      } else {
        if (!formData.otp || formData.otp.length !== 6) {
          setError('Please enter the 6-digit OTP');
          return;
        }
        await verifyOTP(formData.phone, formData.otp);
        
        // Check onboarding status
        const user = useAuthStore.getState().user;
        const onboardingResponse = await axios.get(`${API_URL}/api/onboarding/status/${user.id}`);
        if (onboardingResponse.data.onboarding_completed) {
          navigate('/dashboard');
        } else {
          navigate('/onboarding');
        }
      }
    } catch (err) {
      setError(err.message || 'An error occurred during phone authentication.');
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-primary-50 to-white flex items-center justify-center p-4">
      <div className="w-full max-w-md">
        <div className="bg-white p-8 sm:p-10 rounded-3xl shadow-2xl border border-secondary-100">
          
          <h2 className="text-3xl font-extrabold text-secondary-900 text-center mb-2">
            Welcome Back to NutriDine
          </h2>
          <p className="text-center text-secondary-500 mb-8">
            Sign in to continue your personalized health journey.
          </p>

          {/* Authentication Method Tabs */}
          <div className="flex bg-secondary-100 rounded-xl p-1 mb-6">
            <button
              onClick={() => { setAuthMethod('email'); setError(''); setOtpSent(false); }}
              className={`flex-1 py-2.5 rounded-xl text-sm font-semibold transition-all duration-200 ${
                authMethod === 'email' ? 'bg-white text-primary-700 shadow-md' : 'text-secondary-600 hover:text-secondary-800'
              }`}
            >
              Email & Password
            </button>
            <button
              onClick={() => { setAuthMethod('phone'); setError(''); }}
              className={`flex-1 py-2.5 rounded-xl text-sm font-semibold transition-all duration-200 ${
                authMethod === 'phone' ? 'bg-white text-primary-700 shadow-md' : 'text-secondary-600 hover:text-secondary-800'
              }`}
            >
              Phone & OTP
            </button>
          </div>

          {/* Global Error Display */}
          {error && (
            <div className="mb-6 p-3 text-sm text-red-700 bg-red-100 rounded-xl border border-red-200">
              {error}
            </div>
          )}
          
          {/* --- Email/Password Form --- */}
          {authMethod === 'email' && (
            <form onSubmit={handleEmailLogin} className="space-y-6">
              
              {/* Email Address */}
              <div className="relative">
                <Mail className="absolute left-3 top-1/2 -translate-y-1/2 h-5 w-5 text-secondary-400" />
                <input
                  type="email"
                  name="email"
                  placeholder="Email Address"
                  value={formData.email}
                  onChange={handleChange}
                  className="w-full pl-10 pr-4 py-3 rounded-xl border border-secondary-200 focus:ring-2 focus:ring-primary-500 focus:border-transparent outline-none transition-all shadow-sm"
                  disabled={isLoading}
                />
              </div>

              {/* Password */}
              <div className="relative">
                <Lock className="absolute left-3 top-1/2 -translate-y-1/2 h-5 w-5 text-secondary-400" />
                <input
                  type="password"
                  name="password"
                  placeholder="Password"
                  value={formData.password}
                  onChange={handleChange}
                  className="w-full pl-10 pr-4 py-3 rounded-xl border border-secondary-200 focus:ring-2 focus:ring-primary-500 focus:border-transparent outline-none transition-all shadow-sm"
                  disabled={isLoading}
                />
              </div>

              <div className="flex justify-end text-sm">
                <Link to="/forgot-password" className="font-medium text-primary-600 hover:text-primary-700">
                  Forgot Password?
                </Link>
              </div>

              <button
                type="submit"
                disabled={isLoading}
                className="w-full flex items-center justify-center btn btn-primary py-3.5 text-base font-semibold shadow-lg hover:shadow-xl transition-all duration-200 disabled:opacity-50 disabled:cursor-not-allowed"
              >
                {isLoading ? (
                  <span className="flex items-center justify-center space-x-2">
                    <Loader2 className="animate-spin" size={20} />
                    <span>Signing In...</span>
                  </span>
                ) : (
                  'Sign In'
                )}
              </button>
            </form>
          )}

          {/* --- Phone/OTP Form --- */}
          {authMethod === 'phone' && (
            <form onSubmit={handlePhoneSubmit} className="space-y-6">
              {/* Phone Number Input */}
              <div className="relative">
                <Phone className="absolute left-3 top-1/2 -translate-y-1/2 h-5 w-5 text-secondary-400" />
                <input
                  type="tel"
                  name="phone"
                  placeholder="Phone Number (e.g., +23480...)"
                  value={formData.phone}
                  onChange={handleChange}
                  className="w-full pl-10 pr-4 py-3 rounded-xl border border-secondary-200 focus:ring-2 focus:ring-primary-500 focus:border-transparent outline-none transition-all shadow-sm"
                  disabled={isLoading || otpSent}
                />
              </div>

              {/* OTP Input */}
              {otpSent && (
                <div className="relative">
                  <Lock className="absolute left-3 top-1/2 -translate-y-1/2 h-5 w-5 text-secondary-400" />
                  <input
                    type="text"
                    name="otp"
                    placeholder="6-Digit Verification Code (OTP)"
                    maxLength="6"
                    value={formData.otp}
                    onChange={handleChange}
                    className="w-full pl-10 pr-4 py-3 rounded-xl border border-secondary-200 focus:ring-2 focus:ring-primary-500 focus:border-transparent outline-none transition-all shadow-sm"
                    disabled={isLoading}
                  />
                </div>
              )}
              
              {otpSent && (
                <p className="text-sm text-center text-secondary-500">
                    Verification code sent. Didn't receive it?{' '}
                    <button 
                        type="button" 
                        onClick={() => { setOtpSent(false); setFormData(prev => ({ ...prev, otp: '' })); setError(''); }} 
                        className="font-medium text-primary-600 hover:text-primary-700 disabled:opacity-50"
                        disabled={isLoading}
                    >
                        Change Number / Resend
                    </button>
                </p>
              )}

              <button
                type="submit"
                disabled={isLoading}
                className="w-full flex items-center justify-center btn btn-primary py-3.5 text-base font-semibold shadow-lg hover:shadow-xl transition-all duration-200 disabled:opacity-50 disabled:cursor-not-allowed"
              >
                {isLoading ? (
                  <span className="flex items-center justify-center space-x-2">
                    <Loader2 className="animate-spin" size={20} />
                    <span>{otpSent ? 'Verifying...' : 'Sending OTP...'}</span>
                  </span>
                ) : (
                  <span>{otpSent ? 'Verify & Sign In' : 'Send Code'}</span>
                )}
              </button>
            </form>
          )}
          
          {/* Separator */}
          <div className="relative my-8">
            <div className="absolute inset-0 flex items-center">
              <div className="w-full border-t border-secondary-200"></div>
            </div>
            <div className="relative flex justify-center text-sm">
              <span className="px-3 bg-white text-secondary-500">
                Or continue with
              </span>
            </div>
          </div>
          
          {/* Social Logins */}
          <div className="grid grid-cols-2 gap-4">
            <button
              onClick={() => handleSocialLogin('google')}
              disabled={isLoading}
              className="w-full inline-flex justify-center py-2.5 px-4 border border-secondary-200 rounded-xl shadow-sm bg-white text-sm font-medium text-secondary-700 hover:bg-secondary-50 transition-colors"
            >
              <Chrome className="h-5 w-5 text-blue-500" />
              <span className="ml-2">Google</span>
            </button>
            <button
              onClick={() => handleSocialLogin('apple')}
              disabled={isLoading}
              className="w-full inline-flex justify-center py-2.5 px-4 border border-secondary-200 rounded-xl shadow-sm bg-white text-sm font-medium text-secondary-700 hover:bg-secondary-50 transition-colors"
            >
              <Apple className="h-5 w-5 text-black" />
              <span className="ml-2">Apple</span>
            </button>
          </div>

          <p className="mt-8 text-center text-sm text-secondary-600">
            Don't have an account?{' '}
            <Link to="/signup" className="font-medium text-primary-600 hover:text-primary-500">
              Sign up
            </Link>
          </p>
          
          <div className="mt-4 text-center">
            <p className="text-xs text-secondary-500">
              By signing in, you agree to our{' '}
              <Link to="/legal/terms" className="underline hover:text-secondary-800">Terms of Service</Link>{' '}
              and{' '}
              <Link to="/legal/privacy" className="underline hover:text-secondary-800">Privacy Policy</Link>
            </p>
          </div>
        </div>
      </div>
    </div>
  );
};

export default SignIn;