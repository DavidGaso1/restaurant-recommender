import { useEffect, useState } from 'react';
import { useAuthStore } from '@/store';
import axios from 'axios';
import { Target, Activity, Utensils, Heart, AlertCircle, Leaf, Droplets } from 'lucide-react';

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

const UserProfileSummary = () => {
  const { user } = useAuthStore();
  const [profile, setProfile] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchProfile = async () => {
      if (!user?.id) return;
      
      try {
        const response = await axios.get(`${API_URL}/api/user/profile/${user.id}`);
        setProfile(response.data);
      } catch (error) {
        console.error('Failed to fetch profile:', error);
      } finally {
        setLoading(false);
      }
    };

    fetchProfile();
  }, [user?.id]);

  if (loading) {
    return (
      <div className="bg-white rounded-2xl shadow-lg p-6">
        <div className="animate-pulse space-y-4">
          <div className="h-4 bg-gray-200 rounded w-1/4"></div>
          <div className="h-20 bg-gray-200 rounded"></div>
        </div>
      </div>
    );
  }

  if (!profile || !profile.health_profile) {
    return (
      <div className="bg-gradient-to-r from-green-50 to-blue-50 border-2 border-green-200 rounded-2xl p-6">
        <div className="flex items-start gap-4">
          <AlertCircle className="w-6 h-6 text-green-600 flex-shrink-0 mt-1" />
          <div>
            <h3 className="font-bold text-gray-900 mb-2">Complete Your Health Profile</h3>
            <p className="text-sm text-gray-600 mb-4">
              Get personalized food recommendations by completing your health profile.
            </p>
            <a
              href="/onboarding"
              className="inline-block px-6 py-2 bg-green-600 text-white rounded-lg hover:bg-green-700 transition-all font-semibold"
            >
              Complete Profile →
            </a>
          </div>
        </div>
      </div>
    );
  }

  const { health_profile } = profile;

  return (
    <div className="bg-white rounded-2xl shadow-lg p-6 space-y-6">
      {/* Welcome Header */}      <div className="border-b border-gray-200 pb-4">
        <h2 className="text-2xl font-bold text-gray-900 mb-1">
          Welcome back, {user?.name?.split(' ')[0] || 'there'}! 👋
        </h2>
        <p className="text-gray-600">Here's your personalized health profile</p>
      </div>

      {/* Health Goal */}
      {health_profile.health_goal && (
        <div className="flex items-start gap-3 p-4 bg-green-50 rounded-xl">
          <Target className="w-5 h-5 text-green-600 mt-0.5" />
          <div>
            <p className="text-xs font-semibold text-gray-600 uppercase">Your Goal</p>
            <p className="font-bold text-gray-900">{health_profile.health_goal}</p>
          </div>
        </div>
      )}

      {/* Stats Grid */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
        {health_profile.current_weight && (
          <div className="text-center p-3 bg-blue-50 rounded-lg">
            <p className="text-xs text-gray-600 mb-1">Current</p>
            <p className="text-lg font-bold text-gray-900">{health_profile.current_weight}kg</p>
          </div>
        )}
        {health_profile.target_weight && (
          <div className="text-center p-3 bg-green-50 rounded-lg">
            <p className="text-xs text-gray-600 mb-1">Target</p>
            <p className="text-lg font-bold text-gray-900">{health_profile.target_weight}kg</p>
          </div>
        )}
        {health_profile.activity_level && (
          <div className="text-center p-3 bg-purple-50 rounded-lg">
            <Activity className="w-5 h-5 text-purple-600 mx-auto mb-1" />
            <p className="text-xs font-semibold text-gray-900">{health_profile.activity_level}</p>
          </div>
        )}
        {health_profile.meal_frequency && (
          <div className="text-center p-3 bg-orange-50 rounded-lg">
            <Utensils className="w-5 h-5 text-orange-600 mx-auto mb-1" />
            <p className="text-xs font-semibold text-gray-900">{health_profile.meal_frequency} meals/day</p>
          </div>
        )}
      </div>

      {/* Dietary Info */}
      <div className="space-y-3">
        {profile.dietary_preferences && profile.dietary_preferences.length > 0 && (
          <div>
            <p className="text-xs font-semibold text-gray-600 mb-2 flex items-center gap-1">
              <Leaf className="w-4 h-4" /> Diet Style
            </p>
            <div className="flex flex-wrap gap-2">
              {profile.dietary_preferences.map((pref, index) => (
                <span key={index} className="px-3 py-1 bg-green-100 text-green-700 rounded-full text-sm font-medium">
                  {pref}
                </span>
              ))}
            </div>
          </div>
        )}

        {profile.allergies && profile.allergies.length > 0 && (
          <div>
            <p className="text-xs font-semibold text-gray-600 mb-2 flex items-center gap-1">
              <AlertCircle className="w-4 h-4" /> Allergies
            </p>
            <div className="flex flex-wrap gap-2">
              {profile.allergies.map((allergy, index) => (
                <span key={index} className="px-3 py-1 bg-red-100 text-red-700 rounded-full text-sm font-medium">
                  {allergy}
                </span>
              ))}
            </div>
          </div>
        )}

        {profile.favorite_cuisines && profile.favorite_cuisines.length > 0 && (
          <div>
            <p className="text-xs font-semibold text-gray-600 mb-2">Favorite Cuisines</p>
            <div className="flex flex-wrap gap-2">
              {profile.favorite_cuisines.map((cuisine, index) => (
                <span key={index} className="px-3 py-1 bg-blue-100 text-blue-700 rounded-full text-sm">
                  {cuisine}
                </span>
              ))}
            </div>
          </div>
        )}

        {health_profile.hydration_level && (
          <div className="flex items-center gap-2 px-3 py-2 bg-cyan-50 rounded-lg">
            <Droplets className="w-4 h-4 text-cyan-600" />
            <span className="text-sm text-gray-700">
              Daily water intake: <strong>{health_profile.hydration_level}</strong>
            </span>
          </div>
        )}
      </div>

      {/* Edit Link */}
      <div className="pt-4 border-t border-gray-200">
        <a
          href="/onboarding"
          className="text-sm text-green-600 hover:text-green-700 font-semibold"
        >
          Update your profile →
        </a>
      </div>
    </div>
  );
};

export default UserProfileSummary;
