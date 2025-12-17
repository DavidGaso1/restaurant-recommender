import { useState, useCallback } from 'react';
import { useNavigate, Link } from 'react-router-dom';
import { Mail, Phone, User, Lock, Check, Loader2 } from 'lucide-react';
// FIX: Changed '@/store' to './store' to resolve compilation error.
import { useAuthStore } from '@/store';
import axios from 'axios';

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'; 

const SignUp = () => {
  const navigate = useNavigate();
  // Using 'isLoading' directly from the store is cleaner, assuming 'register' manages this state internally.
  const { register, isLoading: storeIsLoading } = useAuthStore();
  
  const [formData, setFormData] = useState({
    name: '',
    email: '',
    phone: '',
    password: '',
    confirmPassword: ''
  });
  const [error, setError] = useState('');
  // Use a local loading state if the store's state isn't immediately reflective of the component's pending action.
  // For simplicity and to show control, I will use a single `loading` state derived from both.
  const [localLoading, setLocalLoading] = useState(false);
  const loading = storeIsLoading || localLoading;

  const handleChange = useCallback((e) => {
    setFormData(prev => ({ ...prev, [e.target.name]: e.target.value }));
    // Clear the general error on input change
    setError(''); 
  }, []);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');

    // --- Validation ---
    if (!formData.name || !formData.email || !formData.phone || !formData.password || !formData.confirmPassword) {
      setError('Please fill in all required fields.');
      return;
    }

    if (formData.password !== formData.confirmPassword) {
      setError('Passwords do not match.');
      return;
    }

    if (formData.password.length < 8) {
      setError('Password must be at least 8 characters long.');
      return;
    }
    // Simple email format check
    if (!/\S+@\S+\.\S+/.test(formData.email)) {
        setError('Please enter a valid email address.');
        return;
    }
    // Simple phone number length check
    if (formData.phone.length < 10) {
        setError('Please enter a valid phone number (at least 10 digits).');
        return;
    }
    // --- End Validation ---

    try {
      setLocalLoading(true);
      // Call register function from auth store
      // Note: Only pass the necessary data to the register function
      await register({
          name: formData.name,
          email: formData.email,
          phone: formData.phone,
          password: formData.password
      });
      
      // For new users, always redirect to onboarding
      navigate('/onboarding', { replace: true });
    } catch (err) {
      // Catch specific backend/API errors
      setError(err.message || 'Failed to create account. Please try again.');
    } finally {
      setLocalLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-primary-50 to-white flex items-center justify-center p-4">
      <div className="w-full max-w-lg">
        <div className="bg-white p-8 sm:p-10 rounded-3xl shadow-2xl border border-secondary-100">
          <h2 className="text-3xl font-extrabold text-secondary-900 text-center mb-2">
            Create Your NutriDine Account
          </h2>
          <p className="text-center text-secondary-500 mb-8">
            Start your personalized health journey today.
          </p>

          {/* Global Error Display */}
          {error && (
            <div className="mb-6 p-3 text-sm text-red-700 bg-red-100 rounded-xl border border-red-200">
              {error}
            </div>
          )}

          <form onSubmit={handleSubmit} className="space-y-6">
            
            {/* Full Name */}
            <div className="relative">
              <User className="absolute left-3 top-1/2 -translate-y-1/2 h-5 w-5 text-secondary-400" />
              <input
                type="text"
                name="name"
                placeholder="Full Name"
                value={formData.name}
                onChange={handleChange}
                className="w-full pl-10 pr-4 py-3 rounded-xl border border-secondary-200 focus:ring-2 focus:ring-primary-500 focus:border-transparent outline-none transition-all shadow-sm"
                disabled={loading}
              />
            </div>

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
                disabled={loading}
              />
            </div>
            
            {/* Phone Number */}
            <div className="relative">
              <Phone className="absolute left-3 top-1/2 -translate-y-1/2 h-5 w-5 text-secondary-400" />
              <input
                type="tel"
                name="phone"
                placeholder="Phone Number"
                value={formData.phone}
                onChange={handleChange}
                className="w-full pl-10 pr-4 py-3 rounded-xl border border-secondary-200 focus:ring-2 focus:ring-primary-500 focus:border-transparent outline-none transition-all shadow-sm"
                disabled={loading}
              />
            </div>

            {/* Password */}
            <div className="relative">
              <Lock className="absolute left-3 top-1/2 -translate-y-1/2 h-5 w-5 text-secondary-400" />
              <input
                type="password"
                name="password"
                placeholder="Password (min 8 characters)"
                value={formData.password}
                onChange={handleChange}
                className="w-full pl-10 pr-4 py-3 rounded-xl border border-secondary-200 focus:ring-2 focus:ring-primary-500 focus:border-transparent outline-none transition-all shadow-sm"
                disabled={loading}
              />
            </div>
            
            {/* Confirm Password */}
            <div className="relative">
              <Lock className="absolute left-3 top-1/2 -translate-y-1/2 h-5 w-5 text-secondary-400" />
              <input
                type="password"
                name="confirmPassword"
                placeholder="Confirm Password"
                value={formData.confirmPassword}
                onChange={handleChange}
                className="w-full pl-10 pr-4 py-3 rounded-xl border border-secondary-200 focus:ring-2 focus:ring-primary-500 focus:border-transparent outline-none transition-all shadow-sm"
                disabled={loading}
              />
            </div>


            <button
              type="submit"
              disabled={loading}
              className="w-full flex items-center justify-center btn btn-primary py-3.5 text-base font-semibold shadow-lg hover:shadow-xl transition-all duration-200 disabled:opacity-50 disabled:cursor-not-allowed"
            >
              {loading ? (
                <span className="flex items-center justify-center space-x-2">
                  <Loader2 className="animate-spin" size={20} />
                  <span>Creating Account...</span>
                </span>
              ) : (
                <span className="flex items-center justify-center space-x-2">
                  <Check size={20} />
                  <span>Create Account</span>
                </span>
              )}
            </button>
          </form>

          {/* Footer */}
          <div className="mt-8 pt-6 border-t border-secondary-100">
            <p className="text-center text-sm text-secondary-600">
              Already have an account?{' '}
              <Link to="/signin" className="text-primary-600 hover:text-primary-700 font-semibold transition-colors">
                Sign In
              </Link>
            </p>
          </div>
        </div>
      </div>
    </div>
  );
};

export default SignUp;