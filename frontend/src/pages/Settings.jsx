import React, { useState, useMemo } from 'react';
import { User, Bell, Shield, CreditCard, LogOut, ChevronRight, Check, Mic } from 'lucide-react';
// FIX: Changed '../store' to './store' to resolve compilation error.
import { useAuthStore } from '../store';
import VoiceSettings from '../components/VoiceSettings'; 

// --- Helper Components ---

// Reusable item for the settings sidebar
const SidebarItem = ({ icon, label, active, onClick }) => (
  <button
    onClick={onClick}
    className={`
      w-full flex items-center p-3 rounded-xl transition-all duration-150
      ${active 
        ? 'bg-primary-50 text-primary-700 font-semibold' 
        : 'text-secondary-600 hover:bg-secondary-50 hover:text-secondary-800'
      }
    `}
  >
    <div className="mr-3">{icon}</div>
    <span className="text-sm">{label}</span>
  </button>
);

// Generic Input Field Group
const InputGroup = ({ label, type = "text", defaultValue, placeholder }) => (
  <div className="space-y-1">
    <label className="block text-sm font-medium text-secondary-700">{label}</label>
    <input
      type={type}
      defaultValue={defaultValue}
      placeholder={placeholder || `Enter your ${label.toLowerCase()}`}
      className="w-full px-4 py-2.5 rounded-xl border border-secondary-200 focus:ring-2 focus:ring-primary-500 focus:border-primary-500/50 outline-none transition-all duration-200 shadow-sm"
    />
  </div>
);

// Toggle Switch Component
const Toggle = ({ label, description, defaultChecked }) => (
  <div className="flex items-start justify-between py-3 border-b border-secondary-100 last:border-b-0">
    <div className="max-w-[80%]">
      <p className="font-medium text-secondary-900">{label}</p>
      <p className="text-sm text-secondary-500">{description}</p>
    </div>
    <label className="relative inline-flex items-center cursor-pointer flex-shrink-0 ml-4">
      <input type="checkbox" className="sr-only peer" defaultChecked={defaultChecked} />
      {/* Visual Toggle */}
      <div className="w-11 h-6 bg-secondary-300 rounded-full peer peer-checked:bg-primary-600 transition-colors duration-200 shadow-inner">
        <div className="absolute top-[3px] left-[3px] w-5 h-5 bg-white rounded-full transition-transform duration-200 peer-checked:translate-x-full shadow-md"></div>
      </div>
    </label>
  </div>
);

// --- Settings Tab Content Components ---

const ProfileSettings = ({ user }) => (
  <div className="space-y-8">
    <h2 className="text-2xl font-bold text-secondary-900 border-b pb-4 mb-4">Personal Information</h2>
    <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
      <InputGroup label="Full Name" defaultValue={user?.name || 'John Doe'} />
      <InputGroup label="Email Address" type="email" defaultValue={user?.email || 'john.doe@example.com'} />
      <InputGroup label="Phone Number" type="tel" defaultValue={user?.phone || '+234 801 234 5678'} />
      <InputGroup label="Location" defaultValue="Lagos, Nigeria" />
    </div>
    <div className="flex justify-end pt-4 border-t">
      <button className="flex items-center bg-primary-600 text-white px-6 py-3 rounded-xl font-semibold hover:bg-primary-700 transition-colors shadow-md hover:shadow-lg">
        <Check size={20} className="mr-2" />
        Save Changes
      </button>
    </div>
  </div>
);

const NotificationSettings = () => (
  <div className="space-y-4">
    <h2 className="text-2xl font-bold text-secondary-900 border-b pb-4 mb-4">Notification Preferences</h2>
    <Toggle 
      label="Email Notifications" 
      description="Receive updates about your account and new features." 
      defaultChecked={true} 
    />
    <Toggle 
      label="In-App Alerts" 
      description="Get real-time alerts for order status and recommendations." 
      defaultChecked={true} 
    />
    <Toggle 
      label="Health Tip Reminders" 
      description="Daily reminders for healthy eating habits and goals." 
      defaultChecked={false} 
    />
    <Toggle 
      label="Marketing Emails" 
      description="Get promotions and special offers." 
      defaultChecked={false} 
    />
  </div>
);

const SecuritySettings = () => (
  <div className="space-y-6">
    <h2 className="text-2xl font-bold text-secondary-900 border-b pb-4 mb-4">Account Security</h2>
    
    {/* Password Change Button */}
    <div className="bg-white p-4 rounded-xl border border-secondary-200 shadow-sm hover:shadow-md transition-shadow">
        <button className="w-full text-left flex justify-between items-center group">
            <div>
                <p className="font-medium text-secondary-900">Change Password</p>
                <p className="text-sm text-secondary-500">Last updated 3 months ago. Click to update.</p>
            </div>
            <ChevronRight size={20} className="text-secondary-400 group-hover:text-primary-600 transition-transform group-hover:translate-x-1" />
        </button>
    </div>

    {/* Two-Factor Authentication Toggle */}
    <Toggle 
      label="Two-Factor Authentication (2FA)" 
      description="Requires a code in addition to your password for sign-in." 
      defaultChecked={true} 
    />

    <h3 className="text-xl font-semibold text-secondary-800 pt-4">Session Management</h3>
    <p className="text-sm text-secondary-500">You are currently logged in on 2 devices.</p>
    <button className="text-sm font-medium text-red-600 hover:text-red-700 transition-colors">
        Log out of all other devices
    </button>
  </div>
);

const BillingSettings = () => (
  <div className="space-y-6">
    <h2 className="text-2xl font-bold text-secondary-900 border-b pb-4 mb-4">Billing & Payments</h2>
    
    <div className="space-y-4 p-4 bg-secondary-50 rounded-xl border border-secondary-100">
        <h3 className="text-lg font-semibold text-secondary-800">Payment Methods</h3>
        <BillingCard icon={CreditCard} lastFour="4242" expiry="12/26" isDefault={true} />
        <BillingCard icon={CreditCard} lastFour="1010" expiry="08/24" isDefault={false} />
        
        <button className="text-primary-600 font-medium hover:text-primary-700 flex items-center text-sm">
            + Add New Payment Method
        </button>
    </div>

    <div className="space-y-3">
        <h3 className="text-lg font-semibold text-secondary-800">Subscription</h3>
        <div className="p-4 bg-green-50 rounded-xl border border-green-200">
            <p className="font-medium text-green-800">NutriDine Premium - Active</p>
            <p className="text-sm text-green-600">Next billing date: Jan 1, 2026 ($9.99/month)</p>
            <button className="mt-2 text-sm font-medium text-primary-600 hover:text-primary-700">Manage Subscription</button>
        </div>
    </div>
  </div>
);

// Simplified Card Component
const BillingCard = ({ icon: Icon, lastFour, expiry, isDefault }) => (
    <div className="flex items-center justify-between p-3 border border-secondary-200 rounded-lg bg-white shadow-sm">
      <div className="flex items-center space-x-3">
        <Icon size={24} className="text-secondary-500" />
        <div>
          <p className="font-medium text-secondary-900">Visa ending in {lastFour}</p>
          <p className="text-sm text-secondary-500">Expires {expiry}</p>
        </div>
      </div>
      {isDefault && (
        <span className="text-xs font-medium text-primary-600 bg-primary-100 px-2 py-0.5 rounded-full">Default</span>
      )}
    </div>
);


// --- Main Component ---

const Settings = () => {
  const [activeTab, setActiveTab] = useState('profile');
  const { user, logout } = useAuthStore();

  const renderContent = useMemo(() => {
    switch (activeTab) {
      case 'profile':
        return <ProfileSettings user={user} />;
      case 'notifications':
        return <NotificationSettings />;
      case 'security':
        return <SecuritySettings />;
      case 'billing':
        return <BillingSettings />;
      case 'voice':
        return <VoiceSettings />;
      default:
        return <ProfileSettings user={user} />;
    }
  }, [activeTab, user]);

  return (
    <div className="min-h-screen bg-secondary-50 py-10 sm:py-12">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <h1 className="text-4xl font-extrabold text-secondary-900 mb-8 sm:mb-12">Settings</h1>
        
        <div className="flex flex-col md:flex-row gap-6">
          
          {/* Sidebar (Navigation) */}
          <div className="w-full md:w-64 flex-shrink-0">
            <div className="bg-white rounded-2xl shadow-xl border border-secondary-100 overflow-hidden p-3">
              <nav className="flex flex-col space-y-1">
                <SidebarItem 
                  icon={<User size={20} />} 
                  label="Profile" 
                  active={activeTab === 'profile'}
                  onClick={() => setActiveTab('profile')}
                />
                <SidebarItem 
                  icon={<Bell size={20} />} 
                  label="Notifications" 
                  active={activeTab === 'notifications'}
                  onClick={() => setActiveTab('notifications')}
                />
                <SidebarItem 
                  icon={<Shield size={20} />} 
                  label="Security" 
                  active={activeTab === 'security'}
                  onClick={() => setActiveTab('security')}
                />
                <SidebarItem 
                  icon={<CreditCard size={20} />} 
                  label="Billing" 
                  active={activeTab === 'billing'}
                  onClick={() => setActiveTab('billing')}
                />
                <SidebarItem 
                  icon={<Mic size={20} />} 
                  label="Voice Assistant" 
                  active={activeTab === 'voice'}
                  onClick={() => setActiveTab('voice')}
                />
                
                {/* Logout Button as a separator item */}
                <div className="pt-2 mt-2 border-t border-secondary-100">
                    <SidebarItem 
                      icon={<LogOut size={20} />} 
                      label="Sign Out" 
                      active={false}
                      onClick={logout}
                    />
                </div>
              </nav>
            </div>
          </div>
          
          {/* Content Area */}
          <div className="flex-1 bg-white p-6 sm:p-8 rounded-2xl shadow-xl border border-secondary-100">
            {renderContent}
          </div>
        </div>
      </div>
    </div>
  );
};

export default Settings;