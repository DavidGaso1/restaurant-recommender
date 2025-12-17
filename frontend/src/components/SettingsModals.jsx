/**
 * Settings Modals Collection
 * Individual modals for each settings feature
 */
import React, { useState } from 'react';
import Modal from './Modal';
import { useAuthStore } from '@/store';
import { useAppSettingsStore } from '@/stores/appSettings';
import { useVoiceStore } from '@/stores/voice';
import { Check, Moon, Sun, Monitor, Bell, Globe, ChevronRight } from 'lucide-react';
import toast from 'react-hot-toast';

// Change Name Modal
export const ChangeNameModal = ({ isOpen, onClose }) => {
  const { user, updateUser } = useAuthStore();
  const [name, setName] = useState(user?.name || '');
  const [loading, setLoading] = useState(false);

  const handleSave = async () => {
    setLoading(true);
    try {
      await updateUser({ name });
      toast.success("Name updated successfully!");
      onClose();
    } catch (error) {
      console.error('Failed to update name:', error);
      toast.error("Failed to update name.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <Modal isOpen={isOpen} onClose={onClose} title="Change Name" size="sm">
      <div className="space-y-6">
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-2">
            Display Name
          </label>
          <input
            type="text"
            value={name}
            onChange={(e) => setName(e.target.value)}
            className="w-full px-4 py-3 border border-gray-300 rounded-xl focus:ring-2 focus:ring-primary-500 focus:border-primary-500"
            placeholder="Enter your name"
          />
          <p className="mt-2 text-sm text-gray-500">
            This name will be displayed across the app
          </p>
        </div>

        <div className="flex gap-3">
          <button
            onClick={onClose}
            className="flex-1 px-4 py-3 border border-gray-300 rounded-xl font-medium text-gray-700 hover:bg-gray-50 transition-colors"
          >
            Cancel
          </button>
          <button
            onClick={handleSave}
            disabled={!name.trim() || loading}
            className="flex-1 px-4 py-3 bg-primary-600 text-white rounded-xl font-medium hover:bg-primary-700 disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
          >
            {loading ? 'Saving...' : 'Save Changes'}
          </button>
        </div>
      </div>
    </Modal>
  );
};

// Change AI Name Modal
export const ChangeAINameModal = ({ isOpen, onClose }) => {
  const { aiName, setAIName } = useAppSettingsStore();
  const [name, setName] = useState(aiName);

  const handleSave = () => {
    setAIName(name);
    toast.success(`AI Name changed to ${name}`);
    onClose();
  };

  const suggestions = ['Ndu', 'NutriBot', 'Chef', 'Buddy', 'Assistant'];

  return (
    <Modal isOpen={isOpen} onClose={onClose} title="Change AI Name" size="sm">
      <div className="space-y-6">
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-2">
            AI Assistant Name
          </label>
          <input
            type="text"
            value={name}
            onChange={(e) => setName(e.target.value)}
            className="w-full px-4 py-3 border border-gray-300 rounded-xl focus:ring-2 focus:ring-primary-500 focus:border-primary-500"
            placeholder="Enter AI name"
          />
          <p className="mt-2 text-sm text-gray-500">
            This name will be used in voice responses and throughout the app
          </p>
        </div>

        <div>
          <p className="text-sm font-medium text-gray-700 mb-3">Suggestions:</p>
          <div className="flex flex-wrap gap-2">
            {suggestions.map((suggestion) => (
              <button
                key={suggestion}
                onClick={() => setName(suggestion)}
                className={`px-4 py-2 rounded-full text-sm font-medium transition-colors ${
                  name === suggestion
                    ? 'bg-primary-100 text-primary-700 border-2 border-primary-600'
                    : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
                }`}
              >
                {suggestion}
              </button>
            ))}
          </div>
        </div>

        <div className="flex gap-3">
          <button
            onClick={onClose}
            className="flex-1 px-4 py-3 border border-gray-300 rounded-xl font-medium text-gray-700 hover:bg-gray-50 transition-colors"
          >
            Cancel
          </button>
          <button
            onClick={handleSave}
            disabled={!name.trim()}
            className="flex-1 px-4 py-3 bg-primary-600 text-white rounded-xl font-medium hover:bg-primary-700 disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
          >
            Save Changes
          </button>
        </div>
      </div>
    </Modal>
  );
};

// Theme Settings Modal
export const ThemeSettingsModal = ({ isOpen, onClose }) => {
  const { theme, setTheme, accentColor, setAccentColor } = useAppSettingsStore();

  const themes = [
    { value: 'light', label: 'Light', icon: Sun, desc: 'Bright and clear' },
    { value: 'dark', label: 'Dark', icon: Moon, desc: 'Easy on the eyes' },
    { value: 'system', label: 'System', icon: Monitor, desc: 'Follow device' }
  ];

  const colors = [
    { value: 'orange', label: 'Orange', class: 'bg-orange-500' },
    { value: 'blue', label: 'Blue', class: 'bg-blue-500' },
    { value: 'green', label: 'Green', class: 'bg-green-500' },
    { value: 'purple', label: 'Purple', class: 'bg-purple-500' },
    { value: 'pink', label: 'Pink', class: 'bg-pink-500' }
  ];

  return (
    <Modal isOpen={isOpen} onClose={onClose} title="Theme Settings" size="md">
      <div className="space-y-8">
        {/* Theme Selection */}
        <div>
          <h3 className="text-sm font-bold text-gray-900 uppercase tracking-wide mb-4">
            Appearance
          </h3>
          <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
            {themes.map(({ value, label, icon: Icon, desc }) => (
              <button
                key={value}
                onClick={() => {
                  setTheme(value);
                  toast.success(`Theme set to ${label}`);
                }}
                className={`p-4 rounded-xl border-2 transition-all ${
                  theme === value
                    ? 'border-primary-600 bg-primary-50'
                    : 'border-gray-200 hover:border-gray-300 bg-white'
                }`}
              >
                <Icon 
                  size={24} 
                  className={` mx-auto mb-2 ${
                    theme === value ? 'text-primary-600' : 'text-gray-400'
                  }`}
                />
                <p className={`font-medium ${
                  theme === value ? 'text-primary-700' : 'text-gray-900'
                }`}>
                  {label}
                </p>
                <p className="text-xs text-gray-500 mt-1">{desc}</p>
                {theme === value && (
                  <Check size={16} className="text-primary-600 mx-auto mt-2" />
                )}
              </button>
            ))}
          </div>
        </div>

        {/* Accent Color  */}
        <div>
          <h3 className="text-sm font-bold text-gray-900 uppercase tracking-wide mb-4">
            Accent Color
          </h3>
          <div className="flex flex-wrap gap-3">
            {colors.map(({ value, label, class: colorClass }) => (
              <button
                key={value}
                onClick={() => {
                  setAccentColor(value);
                  toast.success(`Accent color set to ${label}`);
                }}
                className="relative group"
              >
                <div className={`w-12 h-12 rounded-full ${colorClass} ${
                  accentColor === value 
                    ? 'ring-4 ring-offset-2 ring-primary-600' 
                    : 'hover:ring-2 hover:ring-gray-300'
                } transition-all`}
                >
                  {accentColor === value && (
                    <Check size={20} className="text-white absolute inset-0 m-auto" />
                  )}
                </div>
                <p className="text-xs text-center mt-1 text-gray-600">{label}</p>
              </button>
            ))}
          </div>
          <p className="text-sm text-gray-500 mt-3">
            Note: Full color theming coming soon!
          </p>
        </div>
      </div>
    </Modal>
  );
};

// Notifications Modal
export const NotificationsModal = ({ isOpen, onClose }) => {
  const { notifications, updateNotifications } = useAppSettingsStore();

  const Toggle = ({ label, description, checked, onChange }) => (
    <div className="flex items-start justify-between py-4 border-b border-gray-100 last:border-b-0">
      <div className="flex-1 mr-4">
        <p className="font-medium text-gray-900">{label}</p>
        <p className="text-sm text-gray-500">{description}</p>
      </div>
      <label className="relative inline-flex items-center cursor-pointer flex-shrink-0">
        <input 
          type="checkbox" 
          className="sr-only peer" 
          checked={checked}
          onChange={(e) => onChange(e.target.checked)}
        />
        <div className="w-11 h-6 bg-gray-300 rounded-full peer peer-checked:bg-primary-600 transition-colors shadow-inner">
          <div className="absolute top-[3px] left-[3px] w-5 h-5 bg-white rounded-full transition-transform peer-checked:translate-x-full shadow-md"></div>
        </div>
      </label>
    </div>
  );

  return (
    <Modal isOpen={isOpen} onClose={onClose} title="Notifications" size="md">
      <div className="space-y-1">
        <Toggle
          label="Email Notifications"
          description="Receive updates about your account and new features"
          checked={notifications.email}
          onChange={(checked) => {
            updateNotifications({ email: checked });
            toast.success(`Email notifications ${checked ? 'enabled' : 'disabled'}`);
          }}
        />
        <Toggle
          label="Push Notifications"
          description="Get push notifications on your device"
          checked={notifications.push}
          onChange={(checked) => {
            updateNotifications({ push: checked });
            toast.success(`Push notifications ${checked ? 'enabled' : 'disabled'}`);
          }}
        />
        <Toggle
          label="In-App Alerts"
          description="Real-time alerts for order status and recommendations"
          checked={notifications.inApp}
          onChange={(checked) => {
            updateNotifications({ inApp: checked });
            toast.success(`In-App alerts ${checked ? 'enabled' : 'disabled'}`);
          }}
        />
        <Toggle
          label="Order Updates"
          description="Notifications about your order status"
          checked={notifications.orderUpdates}
          onChange={(checked) => {
            updateNotifications({ orderUpdates: checked });
            toast.success(`Order updates ${checked ? 'enabled' : 'disabled'}`);
          }}
        />
        <Toggle
          label="Health Tips"
          description="Daily reminders for healthy eating habits"
          checked={notifications.healthTips}
          onChange={(checked) => {
            updateNotifications({ healthTips: checked });
            toast.success(`Health tips ${checked ? 'enabled' : 'disabled'}`);
          }}
        />
        <Toggle
          label="Marketing Emails"
          description="Promotions and special offers"
          checked={notifications.marketing}
          onChange={(checked) => {
            updateNotifications({ marketing: checked });
            toast.success(`Marketing emails ${checked ? 'enabled' : 'disabled'}`);
          }}
        />
      </div>
    </Modal>
  );
};

// App Settings Modal
export const AppSettingsModal = ({ isOpen, onClose }) => {
  const { language, setLanguage, defaultPage, setDefaultPage, resetToDefaults } = useAppSettingsStore();

  const languages = [
    { value: 'en', label: 'English' },
    { value: 'yo', label: 'Yoruba' },
    { value: 'ig', label: 'Igbo' },
    { value: 'ha', label: 'Hausa' }
  ];

  const pages = [
    { value: '/dashboard', label: 'Dashboard' },
    { value: '/', label: 'Home' },
    { value: '/search', label: 'Search' },
    { value: '/chat', label: 'Chat' }
  ];

  return (
    <Modal isOpen={isOpen} onClose={onClose} title="App Settings" size="md">
      <div className="space-y-6">
        {/* Language */}
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-3">
            Language
          </label>
          <div className="grid grid-cols-2 gap-3">
            {languages.map(({ value, label }) => (
              <button
                key={value}
                onClick={() => {
                  setLanguage(value);
                  toast.success(`Language changed to ${label}`);
                }}
                className={`p-3 rounded-xl border-2 transition-all flex items-center justify-between ${
                  language === value
                    ? 'border-primary-600 bg-primary-50'
                    : 'border-gray-200 hover:border-gray-300'
                }`}
              >
                <div className="flex items-center gap-2">
                  <Globe size={18} />
                  <span className={`font-medium ${
                    language === value ? 'text-primary-700' : 'text-gray-900'
                  }`}>
                    {label}
                  </span>
                </div>
                {language === value && <Check size={18} className="text-primary-600" />}
              </button>
            ))}
          </div>
        </div>

        {/* Default Page */}
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-3">
            Default Page on Login
          </label>
          <div className="space-y-2">
            {pages.map(({ value, label }) => (
              <button
                key={value}
                onClick={() => {
                  setDefaultPage(value);
                  toast.success(`Default page set to ${label}`);
                }}
                className={`w-full p-3 rounded-xl border-2 transition-all flex items-center justify-between ${
                  defaultPage === value
                    ? 'border-primary-600 bg-primary-50'
                    : 'border-gray-200 hover:border-gray-300'
                }`}
              >
                <span className={`font-medium ${
                  defaultPage === value ? 'text-primary-700' : 'text-gray-900'
                }`}>
                  {label}
                </span>
                {defaultPage === value && <Check size={18} className="text-primary-600" />}
              </button>
            ))}
          </div>
        </div>

        {/* Reset to Defaults */}
        <div className="pt-4 border-t border-gray-200">
          <button
            onClick={() => {
              if (confirm('Reset all app settings to defaults?')) {
                resetToDefaults();
                toast.success("All settings reset to defaults");
              }
            }}
            className="w-full px-4 py-3 border border-red-300 text-red-600 rounded-xl font-medium hover:bg-red-50 transition-colors"
          >
            Reset to Defaults
          </button>
        </div>
      </div>
    </Modal>
  );
};

// Character Customization Modal
export const CharacterCustomizationModal = ({ isOpen, onClose }) => {
  const { aiCharacter, setAICharacter } = useAppSettingsStore();
  const { voiceSettings, updateVoiceSettings } = useVoiceStore();

  const characters = [
    { value: 'receptionist', label: 'Receptionist', desc: 'Warm, professional, and patient', emoji: '👔' },
    { value: 'waiter', label: 'Waiter', desc: 'Attentive, helpful, and friendly', emoji: '🍽️' },
    { value: 'casual', label: 'Casual', desc: 'Relaxed and conversational', emoji: '😊' }
  ];

  const handleSelect = (value) => {
    setAICharacter(value);
    updateVoiceSettings({ personality: value });
    toast.success("AI Character updated!");
  };

  return (
    <Modal isOpen={isOpen} onClose={onClose} title="Character Customization" size="md">
      <div className="space-y-4">
        <p className="text-sm text-gray-600">
          Choose your AI assistant's personality. This affects how {useAppSettingsStore.getState().aiName} responds to you.
        </p>

        <div className="space-y-3">
          {characters.map(({ value, label, desc, emoji }) => (
            <button
              key={value}
              onClick={() => handleSelect(value)}
              className={`w-full p-4 rounded-xl border-2 transition-all text-left ${
                aiCharacter === value
                  ? 'border-primary-600 bg-primary-50'
                  : 'border-gray-200 hover:border-gray-300'
              }`}
            >
              <div className="flex items-start gap-3">
                <div className="text-3xl">{emoji}</div>
                <div className="flex-1">
                  <div className="flex items-center justify-between">
                    <h4 className={`font-semibold ${
                      aiCharacter === value ? 'text-primary-700' : 'text-gray-900'
                    }`}>
                      {label}
                    </h4>
                    {aiCharacter === value && (
                      <Check size={20} className="text-primary-600" />
                    )}
                  </div>
                  <p className="text-sm text-gray-600 mt-1">{desc}</p>
                </div>
              </div>
            </button>
          ))}
        </div>

        <div className="bg-blue-50 border border-blue-200 rounded-lg p-4 mt-6">
          <p className="text-sm text-blue-800">
            <strong>Tip:</strong> This syncs with your voice assistant personality for a consistent experience!
          </p>
        </div>
      </div>
    </Modal>
  );
};
