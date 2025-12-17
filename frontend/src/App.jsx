import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom'
import { useEffect, useState } from 'react'
import { useAuthStore } from '@/store'
import Home from '@/pages/Home'
import Dashboard from '@/pages/Dashboard'
import RestaurantDetail from './pages/RestaurantDetail';
import Search from '@/pages/Search'
import Profile from '@/pages/Profile'
import FoodExaminer from './pages/FoodExaminer';
import SignIn from './pages/SignIn';
import SignUp from './pages/SignUp';
import Chat from './pages/Chat';
import About from './pages/About';
import Contact from './pages/Contact';
import FAQ from './pages/FAQ';
import Blog from './pages/Blog';
import Testimonials from './pages/Testimonials';
import HelpCenter from './pages/HelpCenter';
import Settings from './pages/Settings';
import Cart from './pages/Cart';
import FundAccount from './pages/FundAccount';
import OrderHistory from './pages/OrderHistory';
import Analysis from './pages/Analysis';
import Onboarding from './pages/Onboarding';
import { PrivacyPolicy, TermsOfService, CookiesPolicy, PaymentPolicy, RefundPolicy, SecurityPolicy } from './pages/Legal';
import Layout from './components/Layout';
import AdminLayout from './components/AdminLayout';
import AdminDashboard from './pages/admin/AdminDashboard';
import AdminUsers from './pages/admin/Users';
import AdminRestaurants from './pages/admin/Restaurants';
import AdminAnalytics from './pages/admin/Analytics';
import VoiceButton from './components/VoiceButton';
import VoiceInterface from './components/VoiceInterface';
import NutriVoicePage from './pages/NutriVoicePage';

import { Toaster } from 'react-hot-toast';

function App() {
  const { user, initAuth } = useAuthStore()
  const [isInitialized, setIsInitialized] = useState(false)

  useEffect(() => {
    // Initialize auth on app mount
    const init = async () => {
      await initAuth()
      setIsInitialized(true)
    }
    init()
  }, [initAuth])

  // Show loading while initializing auth
  if (!isInitialized) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-secondary-50">
        <div className="text-center">
          <div className="w-16 h-16 border-4 border-primary-600 border-t-transparent rounded-full animate-spin mx-auto mb-4"></div>
          <p className="text-secondary-600">Loading...</p>
        </div>
      </div>
    )
  }

  return (
    <BrowserRouter future={{ v7_startTransition: true, v7_relativeSplatPath: true }}>
      <Toaster position="top-center" containerStyle={{ zIndex: 99999 }} />
      <Routes>
        <Route element={<Layout />}>
          <Route path="/" element={!user ? <Home /> : <Navigate to="/dashboard" />} />
          <Route path="/search" element={<Search />} />
          <Route path="restaurant/:id" element={<RestaurantDetail />} />
          <Route path="food-examiner" element={<FoodExaminer />} />
          <Route path="chat" element={<Chat />} />
          <Route path="about" element={<About />} />
          <Route path="contact" element={<Contact />} />
          <Route path="faq" element={<FAQ />} />
          <Route path="blog" element={<Blog />} />
          <Route path="testimonials" element={<Testimonials />} />
          <Route path="help" element={<HelpCenter />} />
          <Route path="settings" element={<Settings />} />
          <Route path="privacy-policy" element={<PrivacyPolicy />} />
          <Route path="terms-of-service" element={<TermsOfService />} />
          <Route path="cookie-policy" element={<CookiesPolicy />} />
          <Route path="payment-policy" element={<PaymentPolicy />} />
          <Route path="refund-policy" element={<RefundPolicy />} />
          <Route path="security-policy" element={<SecurityPolicy />} />
          <Route path="/signin" element={!user ? <SignIn /> : <Navigate to="/dashboard" />} />
          <Route path="/signup" element={!user ? <SignUp /> : <Navigate to="/dashboard" />} />
          <Route
            path="/onboarding"
            element={user ? <Onboarding /> : <Navigate to="/signin" />}
          />
          <Route
            path="/dashboard"
            element={user ? <Dashboard /> : <Navigate to="/signin" />}
          />
          <Route
            path="/profile"
            element={user ? <Profile /> : <Navigate to="/signin" />}
          />
          <Route
            path="/cart"
            element={user ? <Cart /> : <Navigate to="/signin" />}
          />
          <Route
            path="/fund-account"
            element={user ? <FundAccount /> : <Navigate to="/signin" />}
          />
          <Route
            path="/orders"
            element={user ? <OrderHistory /> : <Navigate to="/signin" />}
          />
          <Route
            path="/analysis"
            element={user ? <Analysis /> : <Navigate to="/signin" />}
          />
          <Route
            path="/nutrivoice"
            element={user ? <NutriVoicePage /> : <Navigate to="/signin" />}
          />
        </Route>

        {/* Admin Routes */}
        <Route element={<AdminLayout />}>
          <Route
            path="/admin"
            element={user ? <AdminDashboard /> : <Navigate to="/signin" />}
          />
          <Route
            path="/admin/users"
            element={user ? <AdminUsers /> : <Navigate to="/signin" />}
          />
          <Route
            path="/admin/restaurants"
            element={user ? <AdminRestaurants /> : <Navigate to="/signin" />}
          />
          <Route
            path="/admin/analytics"
            element={user ? <AdminAnalytics /> : <Navigate to="/signin" />}
          />
        </Route>
      </Routes>
    </BrowserRouter>
  )
}

export default App
