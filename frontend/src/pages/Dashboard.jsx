import { useState, useEffect } from 'react';
import { useAuthStore, useUserPlanStore, useFavoriteStore } from '@/store';
import { usePaymentStore } from '@/stores/payment';
import { Activity, Calendar, TrendingUp, Heart, Clock, Wallet, Plus, X } from 'lucide-react';
import { Link } from 'react-router-dom';
import HealthAdvisorChat from '@/components/HealthAdvisorChat';
import FoodExaminer from './FoodExaminer';
import CaloriesAnalysisModal from '@/components/CaloriesAnalysisModal';
import RestaurantCard from '@/components/RestaurantCard';

const Dashboard = () => {
  const { user, token } = useAuthStore();
  const { userPlan } = useUserPlanStore();
  const { balance, fetchBalance } = usePaymentStore();
  const { favorites } = useFavoriteStore();
  const [showChat, setShowChat] = useState(false);
  const [isChatMinimized, setIsChatMinimized] = useState(false);
  const [activeTab, setActiveTab] = useState('overview');
  const [showCaloriesAnalysis, setShowCaloriesAnalysis] = useState(false);
  const [showFavorites, setShowFavorites] = useState(false);

  useEffect(() => {
    if (token) {
      fetchBalance(token).catch(() => {
        // Silently handle balance fetch errors
        console.warn('Could not fetch balance');
      });
    }
  }, [token, fetchBalance]);

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
      <div className="mb-10">
        <h1 className="text-3xl font-bold text-secondary-900">
          Welcome back, <span className="text-primary-600">{user?.name || 'User'}</span>!
        </h1>
        <p className="text-secondary-600 mt-2">Here's your nutritional overview for today.</p>
      </div>

      {/* Dashboard Tabs */}
      <div className="flex space-x-1 bg-secondary-100 p-1 rounded-xl mb-8 w-fit">
        <button
          onClick={() => setActiveTab('overview')}
          className={`px-6 py-2.5 rounded-lg text-sm font-semibold transition-all duration-200 ${
            activeTab === 'overview' 
              ? 'bg-white text-primary-700 shadow-sm' 
              : 'text-secondary-600 hover:text-secondary-900 hover:bg-secondary-200/50'
          }`}
        >
          Overview
        </button>
        <button
          onClick={() => setActiveTab('examiner')}
          className={`px-6 py-2.5 rounded-lg text-sm font-semibold transition-all duration-200 ${
            activeTab === 'examiner' 
              ? 'bg-white text-primary-700 shadow-sm' 
              : 'text-secondary-600 hover:text-secondary-900 hover:bg-secondary-200/50'
          }`}
        >
          Food Examiner
        </button>
      </div>

      {activeTab === 'overview' ? (
        <>
          {/* Stats Grid */}
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-12">
            <Link to="/fund-account">
              <StatCard 
                icon={<Wallet className="text-primary-600" size={24} />}
                label="Wallet Balance"
                value={`₦${balance?.toLocaleString('en-NG', { minimumFractionDigits: 2 }) || '0.00'}`}
                subtext="Click to fund"
              />
            </Link>
            <StatCard 
              icon={<Activity className="text-primary-600" size={24} />}
              label="Health Score"
              value="25"
              trend="+2.5%"
              trendUp={true}
            />
            
            <StatCard 
              icon={<Calendar className="text-accent-600" size={24} />}
              label="Streak"
              value="12 Days"
              subtext="Keep it up!"
            />
            <StatCard 
              icon={<TrendingUp className="text-blue-600" size={24} />}
              label="Calories"
              value="1,250"
              subtext={`/ ${userPlan.dailyCalories.toLocaleString()} kcal`}
              action={
                <Link 
                  to="/analysis"
                  className="mt-2 text-xs font-semibold text-primary-600 hover:text-primary-700 hover:underline flex items-center"
                >
                  Detailed Analysis
                </Link>
              }
            />
            <div onClick={() => setShowFavorites(true)} className="cursor-pointer">
              <StatCard 
                icon={<Heart className="text-red-500" size={24} />}
                label="Favorites"
                value={favorites.length.toString()}
                subtext="Saved items"
              />
            </div>
          </div>

          <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
            {/* Recent Activity */}
            <div className="lg:col-span-2 bg-white rounded-2xl border border-secondary-100 p-6 shadow-sm">
              <div className="flex justify-between items-center mb-6">
                <h2 className="text-xl font-bold text-secondary-900">Recent Activity</h2>
                <Link to="/history" className="text-primary-600 text-sm font-medium hover:text-primary-700">
                  View All
                </Link>
              </div>
              
              <div className="space-y-6">
                {[1, 2, 3].map((i) => (
                  <div key={i} className="flex items-center p-4 rounded-xl bg-secondary-50 hover:bg-secondary-100 transition-colors">
                    <div className="w-12 h-12 rounded-lg bg-white flex items-center justify-center text-2xl shadow-sm mr-4">
                      🥗
                    </div>
                    <div className="flex-grow">
                      <h4 className="font-bold text-secondary-900">Mediterranean Salad</h4>
                      <p className="text-sm text-secondary-500">Green Garden • Lunch</p>
                    </div>
                    <div className="text-right">
                      <div className="font-bold text-secondary-900">450 kcal</div>
                      <div className="text-xs text-secondary-500 flex items-center justify-end">
                        <Clock size={12} className="mr-1" /> 2h ago
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            </div>

            {/* Quick Actions */}
            <div className="space-y-6">
              <div className="bg-gradient-to-br from-primary-600 to-primary-800 rounded-2xl p-6 text-white shadow-lg shadow-primary-600/30">
                <h3 className="text-xl font-bold mb-2">Weekly Goal</h3>
                <p className="text-primary-100 mb-6">You're on track to meet your protein goals!</p>
                <div className="w-full bg-primary-900/30 rounded-full h-2 mb-2">
                  <div className="bg-white rounded-full h-2 w-3/4" />
                </div>
                <div className="flex justify-between text-sm text-primary-100">
                  <span>Progress</span>
                  <span>75%</span>
                </div>
              </div>

              <div className="bg-white rounded-2xl border border-secondary-100 p-6 shadow-sm">
                <h3 className="text-xl font-bold text-secondary-900 mb-4">Quick Actions</h3>
                <div className="space-y-3">
                  <Link to="/search" className="btn btn-secondary w-full justify-start">
                    <Activity size={18} className="mr-3 text-primary-600" /> Log Meal
                  </Link>
                  <Link to="/profile" className="btn btn-secondary w-full justify-start">
                    <TrendingUp size={18} className="mr-3 text-accent-600" /> Update Goals
                  </Link>
                  <button
                    onClick={() => {
                      setShowChat(true);
                      setIsChatMinimized(false);
                    }}
                    className="btn btn-primary w-full justify-start shadow-lg hover:shadow-xl"
                  >
                    <Heart size={18} className="mr-3" /> Ask AI Advisor
                  </button>
                </div>
              </div>
            </div>
          </div>
        </>
      ) : (
        <div className="bg-white rounded-3xl border border-secondary-100 shadow-sm overflow-hidden">
          <FoodExaminer />
        </div>
      )}

      {/* AI Health Advisor Chat */}
      {showChat && (
        <HealthAdvisorChat
          isMinimized={isChatMinimized}
          onToggleMinimize={() => setIsChatMinimized(!isChatMinimized)}
          onClose={() => {
            setShowChat(false);
            setIsChatMinimized(false);
          }}
        />
      )}

      <CaloriesAnalysisModal 
        isOpen={showCaloriesAnalysis} 
        onClose={() => setShowCaloriesAnalysis(false)} 
      />

      {/* Favorites Modal */}
      {showFavorites && (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/50 backdrop-blur-sm">
          <div className="bg-white rounded-2xl w-full max-w-4xl max-h-[80vh] overflow-hidden flex flex-col shadow-2xl">
            <div className="p-6 border-b border-secondary-100 flex justify-between items-center">
              <h2 className="text-2xl font-bold text-secondary-900 flex items-center">
                <Heart className="text-red-500 mr-2 fill-current" /> 
                Your Favorites ({favorites.length})
              </h2>
              <button 
                onClick={() => setShowFavorites(false)}
                className="p-2 hover:bg-secondary-100 rounded-full transition-colors"
              >
                <X size={24} className="text-secondary-500" />
              </button>
            </div>
            
            <div className="p-6 overflow-y-auto">
              {favorites.length === 0 ? (
                <div className="text-center py-12">
                  <Heart size={64} className="mx-auto text-secondary-200 mb-4" />
                  <h3 className="text-xl font-bold text-secondary-900 mb-2">No favorites yet</h3>
                  <p className="text-secondary-600 mb-6">Start exploring and save items you love!</p>
                  <Link 
                    to="/search" 
                    className="btn btn-primary"
                    onClick={() => setShowFavorites(false)}
                  >
                    Browse Food
                  </Link>
                </div>
              ) : (
                <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                  {favorites.map(item => (
                    <div key={item.item_id} className="h-full">
                      <RestaurantCard item={item} />
                    </div>
                  ))}
                </div>
              )}
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

const StatCard = ({ icon, label, value, trend, trendUp, subtext, action }) => (
  <div className="bg-white p-6 rounded-2xl border border-secondary-100 shadow-sm hover:shadow-md transition-shadow h-full">
    <div className="flex items-center justify-between mb-4">
      <div className="p-2 bg-secondary-50 rounded-lg">{icon}</div>
      {trend && (
        <span className={`text-xs font-bold px-2 py-1 rounded-full ${
          trendUp ? 'bg-emerald-100 text-emerald-700' : 'bg-red-100 text-red-700'
        }`}>
          {trend}
        </span>
      )}
    </div>
    <div className="text-3xl font-bold text-secondary-900 mb-1">{value}</div>
    <div className="text-sm text-secondary-500 font-medium">
      {label} {subtext && <span className="font-normal opacity-70">• {subtext}</span>}
    </div>
    {action}
  </div>
);

export default Dashboard;
