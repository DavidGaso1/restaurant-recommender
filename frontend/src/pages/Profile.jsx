import { useState, useMemo } from 'react';
// FIX: Changed '@/store' to '../store' to resolve path alias error.
import { useAuthStore } from '../store';
import { User, Mail, Phone, Shield, Save, CreditCard, Package, Bell, Lock, ChevronDown, ChevronUp, MapPin, Activity, Camera, X, Check, CheckCircle, AlertCircle } from 'lucide-react';
import UserProfileSummary from '../components/UserProfileSummary';
import Modal from '../components/Modal';
import toast from 'react-hot-toast';

// --- Helper Components ---

// Simple component for displaying a row of information
const InfoRow = ({ icon: Icon, label, value, isEditing, onChange, name, type = "text" }) => (
    <div className="flex items-center justify-between py-3 border-b border-secondary-100">
        <div className="flex items-center space-x-3">
            <Icon size={20} className="text-primary-500" />
            <span className="font-medium text-secondary-700">{label}</span>
        </div>
        {isEditing ? (
            <input
                type={type}
                name={name}
                value={value}
                onChange={onChange}
                className="text-right text-secondary-900 font-semibold border-b border-primary-300 focus:border-primary-600 outline-none bg-transparent px-2 py-1"
            />
        ) : (
            <span className="text-secondary-900 font-semibold">{value || 'N/A'}</span>
        )}
    </div>
);

// Component for a customizable section header
const SectionHeader = ({ icon: Icon, title, description, buttonLabel, onButtonClick }) => (
    <div className="flex justify-between items-center pb-4 border-b border-secondary-200 mb-6">
        <div>
            <div className="flex items-center space-x-3">
                <Icon size={24} className="text-primary-600" />
                <h2 className="text-2xl font-bold text-secondary-900">{title}</h2>
            </div>
            {description && <p className="text-sm text-secondary-500 mt-1">{description}</p>}
        </div>
        {buttonLabel && (
            <button
                onClick={onButtonClick}
                className="text-sm font-medium text-primary-600 hover:text-primary-700 transition-colors px-3 py-1.5 rounded-lg border border-primary-200"
            >
                {buttonLabel}
            </button>
        )}
    </div>
);

const HealthProfileTab = () => (
    <div className="space-y-6">
        <UserProfileSummary />
    </div>
);


const AccountTab = ({ user, updateUser }) => {
    const [isEditing, setIsEditing] = useState(false);
    const [isPhoneModalOpen, setIsPhoneModalOpen] = useState(false);
    const [otp, setOtp] = useState('');
    const [formData, setFormData] = useState({
        name: user?.name || '',
        email: user?.email || '',
        phone: user?.phone || '',
        location: 'Lagos, Nigeria' // Mock location for now
    });

    const handleVerifyEmail = () => {
        toast.success(`Verification link sent to ${user?.email || 'your email'}. Please check your inbox.`);
        // In a real app, call API to send verification email
    };

    const handleVerifyPhone = () => {
        setIsPhoneModalOpen(true);
        // In a real app, call API to send OTP
    };

    const submitPhoneVerification = () => {
        if (otp === '1234') { // Mock OTP
            updateUser({ phone_verified: true });
            setIsPhoneModalOpen(false);
            setOtp('');
            toast.success("Phone number verified successfully!");
        } else {
            toast.error("Invalid OTP. Please try again (Hint: use 1234).");
        }
    };

    const handleChange = (e) => {
        setFormData({ ...formData, [e.target.name]: e.target.value });
    };

    const handleSave = async () => {
        try {
            await updateUser(formData);
            setIsEditing(false);
            toast.success("Profile updated successfully!");
        } catch (error) {
            console.error("Failed to update profile:", error);
            toast.error("Failed to update profile. Please try again.");
        }
    };

    return (
        <div className="space-y-8">
            <SectionHeader 
                icon={User} 
                title="Account Information" 
                description="Your basic profile details and contact information." 
                buttonLabel={isEditing ? "Save Changes" : "Edit Profile"}
                onButtonClick={() => isEditing ? handleSave() : setIsEditing(true)} 
            />
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                <InfoRow 
                    icon={User} 
                    label="Name" 
                    value={isEditing ? formData.name : (user?.name || 'User Name')}
                    isEditing={isEditing}
                    onChange={handleChange}
                    name="name"
                />
                <div className="flex items-center justify-between py-3 border-b border-secondary-100">
                    <div className="flex items-center space-x-3">
                        <Mail size={20} className="text-primary-500" />
                        <span className="font-medium text-secondary-700">Email</span>
                    </div>
                    <div className="flex items-center space-x-2">
                        <span className="text-secondary-900 font-semibold">{user?.email || 'user@example.com'}</span>
                        {user?.email_verified ? (
                            <div className="flex items-center text-green-600 space-x-1 bg-green-50 px-2 py-0.5 rounded-full text-xs font-medium">
                                <CheckCircle size={12} />
                                <span>Verified</span>
                            </div>
                        ) : (
                            <button 
                                onClick={handleVerifyEmail}
                                className="flex items-center text-orange-600 space-x-1 bg-orange-50 px-2 py-0.5 rounded-full text-xs font-medium hover:bg-orange-100 transition-colors"
                            >
                                <AlertCircle size={12} />
                                <span>Verify</span>
                            </button>
                        )}
                        <Lock size={14} className="text-secondary-400 ml-1" />
                    </div>
                </div>
                <div className="flex items-center justify-between py-3 border-b border-secondary-100">
                    <div className="flex items-center space-x-3">
                        <Phone size={20} className="text-primary-500" />
                        <span className="font-medium text-secondary-700">Phone</span>
                    </div>
                    <div className="flex items-center space-x-2">
                        <span className="text-secondary-900 font-semibold">{user?.phone || '+234 800 123 4567'}</span>
                        {user?.phone_verified ? (
                            <div className="flex items-center text-green-600 space-x-1 bg-green-50 px-2 py-0.5 rounded-full text-xs font-medium">
                                <CheckCircle size={12} />
                                <span>Verified</span>
                            </div>
                        ) : (
                            <button 
                                onClick={handleVerifyPhone}
                                className="flex items-center text-orange-600 space-x-1 bg-orange-50 px-2 py-0.5 rounded-full text-xs font-medium hover:bg-orange-100 transition-colors"
                            >
                                <AlertCircle size={12} />
                                <span>Verify</span>
                            </button>
                        )}
                        <Lock size={14} className="text-secondary-400 ml-1" />
                    </div>
                </div>
                
                <div className="flex items-center justify-between py-3 border-b border-secondary-100">
                    <div className="flex items-center space-x-3">
                        <MapPin size={20} className="text-primary-500" />
                        <span className="font-medium text-secondary-700">Location</span>
                    </div>
                    {isEditing ? (
                        <button 
                            onClick={() => {
                                if (navigator.geolocation) {
                                    navigator.geolocation.getCurrentPosition(async (position) => {
                                        const { latitude, longitude } = position.coords;
                                        // In a real app, use reverse geocoding here.
                                        // For now, we'll try to fetch from a free API or fallback to coords
                                        try {
                                            const response = await fetch(`https://nominatim.openstreetmap.org/reverse?format=json&lat=${latitude}&lon=${longitude}`);
                                            const data = await response.json();
                                            const address = data.address.city || data.address.town || data.address.state || `${latitude.toFixed(2)}, ${longitude.toFixed(2)}`;
                                            const country = data.address.country || '';
                                            setFormData(prev => ({ ...prev, location: `${address}, ${country}` }));
                                        } catch (e) {
                                            setFormData(prev => ({ ...prev, location: `${latitude.toFixed(4)}, ${longitude.toFixed(4)}` }));
                                        }
                                    }, (error) => {
                                        console.error("Error getting location:", error);
                                        alert("Could not detect location. Please ensure location services are enabled.");
                                    });
                                } else {
                                    alert("Geolocation is not supported by this browser.");
                                }
                            }}
                            className="flex items-center space-x-1 text-sm text-primary-600 hover:text-primary-700 font-medium bg-primary-50 px-3 py-1 rounded-lg transition-colors"
                        >
                            <MapPin size={14} />
                            <span>{formData.location || "Detect Location"}</span>
                        </button>
                    ) : (
                        <span className="text-secondary-900 font-semibold">{formData.location || "Lagos, Nigeria"}</span>
                    )}
                </div>
            </div>
            <div className="pt-4 border-t border-secondary-100">
                <h3 className="text-xl font-semibold text-secondary-800 mb-4">Health Goals</h3>
                <p className="text-secondary-600">Current Goal: Maintain weight and reduce sugar intake.</p>
                <button className="mt-2 text-sm font-medium text-primary-600 hover:text-primary-700">Update Goals</button>
            </div>

            {/* Phone Verification Modal */}
            <Modal isOpen={isPhoneModalOpen} onClose={() => setIsPhoneModalOpen(false)} title="Verify Phone Number" size="sm">
                <div className="space-y-4">
                    <p className="text-sm text-gray-600">
                        We've sent a 4-digit verification code to <strong>{user?.phone}</strong>. 
                        <br/>(Mock: Enter 1234)
                    </p>
                    <div>
                        <label className="block text-sm font-medium text-gray-700 mb-1">Verification Code</label>
                        <input 
                            type="text" 
                            value={otp}
                            onChange={(e) => setOtp(e.target.value)}
                            placeholder="1234"
                            className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 text-center text-lg tracking-widest" 
                            maxLength={4}
                        />
                    </div>
                    <div className="flex justify-end gap-3 mt-6">
                        <button onClick={() => setIsPhoneModalOpen(false)} className="px-4 py-2 text-gray-600 hover:bg-gray-100 rounded-lg">Cancel</button>
                        <button onClick={submitPhoneVerification} className="px-4 py-2 bg-primary-600 text-white rounded-lg hover:bg-primary-700">Verify</button>
                    </div>
                </div>
            </Modal>
        </div>
    );
};

const SecurityTab = () => {
    const [isPasswordModalOpen, setIsPasswordModalOpen] = useState(false);
    const [is2FAEnabled, setIs2FAEnabled] = useState(true);

    return (
        <div className="space-y-6">
            <SectionHeader 
                icon={Shield} 
                title="Security & Access" 
                description="Manage your password and security settings." 
                buttonLabel="Change Password"
                onButtonClick={() => setIsPasswordModalOpen(true)} 
            />
            
            <div className="space-y-3 p-4 bg-secondary-50 rounded-xl border border-secondary-100">
                <InfoRow icon={Lock} label="Password Last Changed" value="3 Months Ago" />
                <div className="flex items-center justify-between py-3 border-b border-secondary-100 last:border-0">
                    <div className="flex items-center space-x-3">
                        <Bell size={20} className="text-primary-500" />
                        <span className="font-medium text-secondary-700">Two-Factor Auth (2FA)</span>
                    </div>
                    <button 
                        onClick={() => {
                            const newState = !is2FAEnabled;
                            setIs2FAEnabled(newState);
                            toast.success(`Two-Factor Authentication ${newState ? 'enabled' : 'disabled'}`);
                        }}
                        className={`relative inline-flex h-6 w-11 items-center rounded-full transition-colors ${is2FAEnabled ? 'bg-green-500' : 'bg-gray-300'}`}
                    >
                        <span className={`inline-block h-4 w-4 transform rounded-full bg-white transition-transform ${is2FAEnabled ? 'translate-x-6' : 'translate-x-1'}`} />
                    </button>
                </div>
            </div>
            
            <div className="pt-4 border-t border-secondary-100">
                <h3 className="text-xl font-semibold text-secondary-800 mb-3">Active Sessions</h3>
                <p className="text-sm text-secondary-600">You are currently logged in on: Mobile and Desktop.</p>
                <button className="mt-2 text-sm font-medium text-red-600 hover:text-red-700">
                    Log Out of All Devices
                </button>
            </div>

            {/* Change Password Modal */}
            <Modal isOpen={isPasswordModalOpen} onClose={() => setIsPasswordModalOpen(false)} title="Change Password" size="sm">
                <div className="space-y-4">
                    <div>
                        <label className="block text-sm font-medium text-gray-700 mb-1">Current Password</label>
                        <input type="password" class="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500" />
                    </div>
                    <div>
                        <label className="block text-sm font-medium text-gray-700 mb-1">New Password</label>
                        <input type="password" class="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500" />
                    </div>
                    <div>
                        <label className="block text-sm font-medium text-gray-700 mb-1">Confirm New Password</label>
                        <input type="password" class="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500" />
                    </div>
                    <div className="flex justify-end gap-3 mt-6">
                        <button onClick={() => setIsPasswordModalOpen(false)} className="px-4 py-2 text-gray-600 hover:bg-gray-100 rounded-lg">Cancel</button>
                        <button onClick={() => {
                            setIsPasswordModalOpen(false);
                            toast.success("Password updated successfully!");
                        }} className="px-4 py-2 bg-primary-600 text-white rounded-lg hover:bg-primary-700">Update Password</button>
                    </div>
                </div>
            </Modal>
        </div>
    );
};

const SubscriptionsTab = () => (
    <div className="space-y-6">
        <SectionHeader 
            icon={Package} 
            title="Subscriptions" 
            description="Details about your current plans and billing." 
        />
        
        <div className="p-5 bg-primary-50 rounded-xl border border-primary-200 shadow-lg">
            <h3 className="text-xl font-bold text-primary-800 mb-2">NutriDine Premium</h3>
            <p className="text-primary-700">Full access to AI Vision, RAG nutrition advice, and no ads.</p>
            <InfoRow icon={CreditCard} label="Status" value={<span className="text-green-700 font-bold">Active</span>} />
            <InfoRow icon={Bell} label="Next Charge" value="$9.99 on 2026/01/01" />
            
            <div className="mt-4 flex space-x-3">
                <button className="text-sm font-medium text-primary-600 hover:text-primary-700">Update Payment</button>
                <button className="text-sm font-medium text-red-600 hover:text-red-700">Cancel Subscription</button>
            </div>
        </div>
    </div>
);

// --- Main Component ---

const Profile = () => {
  const { user, updateUser } = useAuthStore();
  // Renamed isExpanded to isProfileVisible for better clarity on its intent (showing the circle details)
  const [isProfileVisible, setIsProfileVisible] = useState(true); 
  const [activeTab, setActiveTab] = useState('health_profile');

  // Memoize the content rendering for performance (minor optimization here)
  const renderContent = useMemo(() => {
    switch (activeTab) {
      case 'health_profile':
        return <HealthProfileTab />;
      case 'account':
        return <AccountTab user={user} updateUser={updateUser} />;
      case 'security':
        return <SecurityTab />;
      case 'subscriptions':
        return <SubscriptionsTab />;
      default:
        return <HealthProfileTab />;
    }
  }, [activeTab, user]);

  return (
    <div className="min-h-screen bg-secondary-50">
        <div className="max-w-5xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
            
            {/* Header and Profile Card */}
            <div className="bg-white p-6 sm:p-8 rounded-3xl shadow-xl border border-secondary-100 mb-8">
                <div className="flex items-center justify-between">
                    <h1 className="text-3xl font-extrabold text-secondary-900">User Dashboard</h1>
                    {/* Toggle Button for Profile Picture Details */}
                    <button 
                        onClick={() => setIsProfileVisible(!isProfileVisible)}
                        className="text-primary-600 hover:text-primary-700 flex items-center text-sm font-medium transition-colors"
                    >
                        {isProfileVisible ? 'Hide Profile Details' : 'Show Profile Details'}
                        {isProfileVisible ? <ChevronUp size={20} className="ml-1" /> : <ChevronDown size={20} className="ml-1" />}
                    </button>
                </div>
                
                {isProfileVisible && (
                    <div className="mt-8 flex flex-col sm:flex-row items-center sm:items-start space-y-4 sm:space-y-0 sm:space-x-8 transition-all duration-300">
                        {/* Profile Picture */}
                        <div className="relative group">
                            <div className={`w-28 h-28 rounded-full flex items-center justify-center text-3xl font-bold bg-primary-100 text-primary-600 shadow-lg flex-shrink-0 overflow-hidden`}>
                                {user?.avatar ? (
                                    <img src={user.avatar} alt="Profile" className="w-full h-full object-cover" />
                                ) : (
                                    user?.name ? user.name.charAt(0).toUpperCase() : <User size={40} />
                                )}
                            </div>
                            <label className="absolute bottom-0 right-0 bg-white p-2 rounded-full shadow-md border border-gray-200 cursor-pointer hover:bg-gray-50 transition-colors">
                                <Camera size={16} className="text-gray-600" />
                                <input 
                                    type="file" 
                                    className="hidden" 
                                    accept="image/*"
                                    onChange={(e) => {
                                        const file = e.target.files[0];
                                        if (file) {
                                            const reader = new FileReader();
                                            reader.onloadend = async () => {
                                                try {
                                                    await updateUser({ avatar: reader.result });
                                                    toast.success("Profile picture updated!");
                                                } catch (error) {
                                                    console.error("Failed to update profile picture:", error);
                                                    toast.error("Failed to update profile picture. Please try again.");
                                                }
                                            };
                                            reader.readAsDataURL(file);
                                        }
                                    }}
                                />
                            </label>
                        </div>

                        {/* Summary Details */}
                        <div className="flex-1 text-center sm:text-left">
                            <h2 className="text-3xl font-extrabold text-secondary-900">{user?.name || 'NutriDine User'}</h2>
                            <p className="text-lg text-secondary-600 mt-1">{user?.email || 'user@example.com'}</p>
                            <div className="mt-3 flex justify-center sm:justify-start space-x-4 text-sm">
                                <span className="text-secondary-700 flex items-center"><Package size={16} className="mr-1.5 text-primary-500" /> Premium Member</span>
                                <span className="text-secondary-700 flex items-center"><Save size={16} className="mr-1.5 text-primary-500" /> 120 Recipes Saved</span>
                            </div>
                        </div>
                    </div>
                )}
            </div>

            {/* Content Area - Tabs */}
            <div className="bg-white p-6 sm:p-8 rounded-3xl shadow-xl border border-secondary-100">
                {/* Tab Navigation - Modern Pill Style */}
                <div className="flex gap-2 p-2 bg-secondary-50 rounded-2xl mb-8 overflow-x-auto">
                    {[
                        { id: 'health_profile', label: 'Health Profile', icon: Activity },
                        { id: 'account', label: 'Account', icon: User },
                        { id: 'security', label: 'Security', icon: Shield },
                        { id: 'subscriptions', label: 'Subscriptions', icon: Package }
                    ].map((tab) => {
                        const Icon = tab.icon;
                        return (
                            <button
                                key={tab.id}
                                onClick={() => setActiveTab(tab.id)}
                                className={`
                                    relative flex items-center gap-2 px-6 py-3 rounded-xl text-sm font-semibold 
                                    transition-all duration-300 whitespace-nowrap flex-1 justify-center
                                    ${activeTab === tab.id 
                                        ? 'bg-primary-600 text-white shadow-lg shadow-primary-600/30 scale-105' 
                                        : 'text-secondary-600 hover:text-secondary-900 hover:bg-white/60'
                                    }
                                `}
                            >
                                <Icon size={18} className={activeTab === tab.id ? 'animate-pulse' : ''} />
                                <span>{tab.label}</span>
                                {activeTab === tab.id && (
                                    <div className="absolute inset-0 rounded-xl bg-gradient-to-r from-primary-500 to-primary-700 opacity-0 animate-pulse" />
                                )}
                            </button>
                        );
                    })}
                </div>

                {/* Tab Content */}
                {renderContent}
            </div>
        </div>
    </div>
  );
};

export default Profile;