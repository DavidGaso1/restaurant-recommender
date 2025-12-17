import React, { useState } from 'react';
import { ArrowLeft, Calendar, TrendingUp, Activity, Award, ChevronRight, ChevronLeft, Info, Bell, Clock, Check } from 'lucide-react';
import { Link } from 'react-router-dom';
import { useUserPlanStore } from '@/store';
import PlanSelectionModal from '@/components/PlanSelectionModal';

const Analysis = () => {
  console.log('Analysis component rendering...');
  // Mock Data
  const streakDays = 12;
  // currentPlan and dailyGoal moved to state

  
  const weeklyData = [
    { day: 'Mon', calories: 1850, goal: 2000 },
    { day: 'Tue', calories: 1950, goal: 2000 },
    { day: 'Wed', calories: 2100, goal: 2000, over: true },
    { day: 'Thu', calories: 1750, goal: 2000 },
    { day: 'Fri', calories: 1900, goal: 2000 },
    { day: 'Sat', calories: 2200, goal: 2200, weekend: true },
    { day: 'Sun', calories: 1250, goal: 2200, current: true },
  ];

  const macros = [
    { name: 'Protein', current: 85, goal: 140, unit: 'g', color: 'bg-blue-500', text: 'text-blue-600', status: 'On Track' },
    { name: 'Carbohydrates', current: 120, goal: 250, unit: 'g', color: 'bg-emerald-500', text: 'text-emerald-600', status: 'Good' },
    { name: 'Fats', current: 45, goal: 70, unit: 'g', color: 'bg-amber-500', text: 'text-amber-600', status: 'Low' },
  ];

  const nutrients = [
    { name: 'Fiber', current: 15, goal: 30, unit: 'g', percent: 50 },
    { name: 'Sugar', current: 24, goal: 40, unit: 'g', percent: 60 },
    { name: 'Sodium', current: 1200, goal: 2300, unit: 'mg', percent: 52 },
    { name: 'Water', current: 1.5, goal: 3.0, unit: 'L', percent: 50 },
  ];

  const [reminderTime, setReminderTime] = useState('08:00');
  const [reminderEnabled, setReminderEnabled] = useState(false);
  const [showPlanModal, setShowPlanModal] = useState(false);
  const { userPlan, setUserPlan } = useUserPlanStore();

  // Calendar state
  const [selectedDate, setSelectedDate] = useState(new Date());
  const [viewDate, setViewDate] = useState(new Date());
  
  // Mock streak data - simulates user activity streaks
  // In production, this would come from backend API
  const generateMockStreakData = () => {
    const streakData = {};
    const today = new Date();
    // Create a 12-day streak ending today
    for (let i = 0; i < streakDays; i++) {
      const date = new Date(today);
      date.setDate(date.getDate() - i);
      const key = `${date.getFullYear()}-${date.getMonth()}-${date.getDate()}`;
      streakData[key] = {
        hasActivity: true,
        calories: 1800 + Math.floor(Math.random() * 400),
        streak: true
      };
    }
    return streakData;
  };
  const [streakData] = useState(generateMockStreakData());

  const handlePlanUpdate = (newPlan) => {
    setUserPlan(newPlan);
    // TODO: Send to backend API
    console.log('Updating plan:', newPlan);
  };

  const handleTestNotification = () => {
    if (!("Notification" in window)) {
      alert("This browser does not support desktop notification");
    } else if (Notification.permission === "granted") {
      new Notification("NutriDine Reminder", { body: "Time to log your meal! Keep your streak alive! 🥗" });
    } else if (Notification.permission !== "denied") {
      Notification.requestPermission().then(permission => {
        if (permission === "granted") {
          new Notification("NutriDine Reminder", { body: "Time to log your meal! Keep your streak alive! 🥗" });
        }
      });
    }
  };

  // Calendar helper functions
  const getDaysInMonth = (date) => {
    return new Date(date.getFullYear(), date.getMonth() + 1, 0).getDate();
  };

  const getFirstDayOfMonth = (date) => {
    return new Date(date.getFullYear(), date.getMonth(), 1).getDay();
  };

  const isSameDay = (date1, date2) => {
    return date1.getFullYear() === date2.getFullYear() &&
           date1.getMonth() === date2.getMonth() &&
           date1.getDate() === date2.getDate();
  };

  const hasStreak = (date) => {
    const key = `${date.getFullYear()}-${date.getMonth()}-${date.getDate()}`;
    return streakData[key]?.hasActivity || false;
  };

  const navigateMonth = (direction) => {
    const newDate = new Date(viewDate);
    newDate.setMonth(newDate.getMonth() + direction);
    setViewDate(newDate);
  };

  const handleDateClick = (date) => {
    if (date <= new Date()) {
      setSelectedDate(date);
      // TODO: Fetch historical data for this date
      console.log('Selected date:', date);
    }
  };

  const renderCalendar = () => {
    const today = new Date();
    const daysInMonth = getDaysInMonth(viewDate);
    const firstDay = getFirstDayOfMonth(viewDate);
    const days = [];

    // Add empty cells for days before the first day of month
    for (let i = 0; i < firstDay; i++) {
      days.push(
        <div key={`empty-${i}`} className="aspect-square" />
      );
    }

    // Add actual days
    for (let day = 1; day <= daysInMonth; day++) {
      const date = new Date(viewDate.getFullYear(), viewDate.getMonth(), day);
      const isToday = isSameDay(date, today);
      const isSelected = isSameDay(date, selectedDate);
      const isStreak = hasStreak(date);
      const isFuture = date > today;
      const isPast = date < today && !isStreak;
      
      days.push(
        <button
          key={day}
          onClick={() => handleDateClick(date)}
          disabled={isFuture}
          className={`
            aspect-square rounded-lg flex items-center justify-center text-xs font-medium
            transition-all duration-200 relative
            ${isFuture ? 'text-orange-200/30 cursor-not-allowed' : 'cursor-pointer hover:scale-110'}
            ${isToday ? 'bg-white text-orange-600 font-bold ring-2 ring-orange-400 ring-offset-2 ring-offset-orange-500' : ''}
            ${isSelected && !isToday ? 'bg-white/90 text-orange-600 font-bold' : ''}
            ${isStreak && !isToday && !isSelected ? 'bg-white/20 text-white hover:bg-white/30' : ''}
            ${isPast ? 'text-orange-200/50 hover:bg-white/10' : ''}
            ${!isFuture && !isToday && !isSelected ? 'active:scale-95' : ''}
          `}
        >
          {day}
          {isStreak && !isToday && (
            <div className="absolute bottom-1 left-1/2 -translate-x-1/2 w-1 h-1 rounded-full bg-white" />
          )}
        </button>
      );
    }
    return days;
  };

  return (
    <div className="min-h-screen bg-secondary-50 pb-12">
      {/* Header */}
      <div className="bg-white shadow-sm sticky top-0 z-10">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex items-center justify-between h-16">
            <div className="flex items-center">
              <Link to="/dashboard" className="p-2 -ml-2 mr-2 text-secondary-500 hover:text-secondary-900 hover:bg-secondary-100 rounded-full transition-colors">
                <ArrowLeft size={20} />
              </Link>
              <h1 className="text-xl font-bold text-secondary-900">Nutritional Analysis</h1>
            </div>
            <div className="flex items-center gap-2 text-sm text-secondary-500 bg-secondary-100 px-3 py-1 rounded-full">
              <Calendar size={14} />
              <span>{selectedDate.toLocaleDateString('en-US', { month: 'short', day: 'numeric', year: 'numeric' })}</span>
            </div>
          </div>
        </div>
      </div>

      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8 space-y-8">
        
        {/* Streak & Plan Overview */}
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
          {/* Streak Card */}
          <div className="bg-gradient-to-br from-orange-500 to-red-600 rounded-2xl p-6 text-white shadow-lg shadow-orange-500/20 relative overflow-hidden">
            <div className="absolute top-0 right-0 p-4 opacity-10">
              <Award size={120} />
            </div>
            <div className="relative z-10">
              <div className="flex items-center gap-2 mb-2 text-orange-100">
                <Activity size={18} />
                <span className="font-medium">Current Streak</span>
              </div>
              <div className="text-5xl font-bold mb-2">{streakDays} <span className="text-2xl font-normal opacity-80">Days</span></div>
              <p className="text-orange-100 text-sm">You're on fire! Keep logging your meals to maintain your streak.</p>
              
              <div className="mt-6">
                <div className="flex justify-between items-center mb-3">
                  <div className="flex items-center gap-2">
                    <button
                      onClick={() => navigateMonth(-1)}
                      className="p-1.5 hover:bg-white/20 rounded-lg transition-colors"
                      aria-label="Previous month"
                    >
                      <ChevronLeft size={16} />
                    </button>
                    <span className="text-sm font-semibold">
                      {viewDate.toLocaleDateString('en-US', { month: 'long', year: 'numeric' })}
                    </span>
                    <button
                      onClick={() => navigateMonth(1)}
                      className="p-1.5 hover:bg-white/20 rounded-lg transition-colors"
                      aria-label="Next month"
                    >
                      <ChevronRight size={16} />
                    </button>
                  </div>
                  <span className="bg-white/20 px-2 py-0.5 rounded text-xs font-medium">
                    {streakDays} Day Streak
                  </span>
                </div>
                <div className="grid grid-cols-7 gap-1">
                  {['S','M','T','W','T','F','S'].map((d, i) => (
                    <div key={i} className="text-center text-xs text-orange-200 font-medium mb-1">{d}</div>
                  ))}
                  {renderCalendar()}
                </div>
              </div>
            </div>
          </div>

          {/* Reminder & Plan Card */}
          <div className="md:col-span-2 space-y-6">
            {/* Plan Details */}
            <div className="bg-white rounded-2xl p-6 border border-secondary-100 shadow-sm">
              <div className="flex justify-between items-start mb-4">
                <div>
                  <h3 className="text-lg font-bold text-secondary-900">Current Plan</h3>

                  <p className="text-secondary-500">{userPlan.type}</p>
                </div>
                <button 
                  onClick={() => setShowPlanModal(true)}
                  className="text-primary-600 hover:text-primary-700 font-medium text-sm"
                >
                  Change Plan
                </button>
              </div>
              
              <div className="grid grid-cols-3 gap-4 mt-6">


                <div className="text-center p-4 bg-secondary-50 rounded-xl">
                  <div className="text-2xl font-bold text-emerald-600">-0.5</div>
                  <div className="text-xs text-secondary-500 uppercase tracking-wide mt-1">kg / Week</div>
                </div>
                <div className="text-center p-4 bg-secondary-50 rounded-xl">
                  <div className="text-2xl font-bold text-blue-600">85</div>
                  <div className="text-xs text-secondary-500 uppercase tracking-wide mt-1">Health Score</div>
                </div>
              </div>
            </div>

            {/* Reminder Settings */}
            <div className="bg-white rounded-2xl p-6 border border-secondary-100 shadow-sm flex items-center justify-between">
              <div className="flex items-center gap-4">
                <div className={`p-3 rounded-xl ${reminderEnabled ? 'bg-primary-100 text-primary-600' : 'bg-secondary-100 text-secondary-400'}`}>
                  <Bell size={24} />
                </div>
                <div>
                  <h3 className="font-bold text-secondary-900">Daily Reminder</h3>
                  <p className="text-sm text-secondary-500">Get notified to log your meals</p>
                </div>
              </div>

              <div className="flex items-center gap-4">
                <div className="relative">
                  <input 
                    type="time" 
                    value={reminderTime}
                    onChange={(e) => setReminderTime(e.target.value)}
                    disabled={!reminderEnabled}
                    className="pl-9 pr-3 py-2 bg-secondary-50 border border-secondary-200 rounded-lg text-sm font-medium text-secondary-900 focus:outline-none focus:ring-2 focus:ring-primary-500 disabled:opacity-50"
                  />
                  <Clock size={16} className="absolute left-3 top-1/2 -translate-y-1/2 text-secondary-400" />
                </div>
                
                <button 
                  onClick={() => {
                    setReminderEnabled(!reminderEnabled);
                    if (!reminderEnabled) handleTestNotification();
                  }}
                  className={`relative inline-flex h-6 w-11 items-center rounded-full transition-colors focus:outline-none focus:ring-2 focus:ring-primary-500 focus:ring-offset-2 ${
                    reminderEnabled ? 'bg-primary-600' : 'bg-secondary-200'
                  }`}
                >
                  <span
                    className={`inline-block h-4 w-4 transform rounded-full bg-white transition-transform ${
                      reminderEnabled ? 'translate-x-6' : 'translate-x-1'
                    }`}
                  />
                </button>
              </div>
            </div>
          </div>
        </div>

        {/* Weekly Calories Chart */}
        <div className="bg-white rounded-2xl p-6 border border-secondary-100 shadow-sm">
          <div className="flex items-center justify-between mb-8">
            <h3 className="text-lg font-bold text-secondary-900 flex items-center gap-2">
              <TrendingUp className="text-primary-600" size={20} />
              Weekly Calorie Intake
            </h3>
            <div className="flex items-center gap-4 text-sm">
              <div className="flex items-center gap-2">
                <div className="w-3 h-3 rounded-full bg-primary-500"></div>
                <span className="text-secondary-600">Consumed</span>
              </div>
              <div className="flex items-center gap-2">
                <div className="w-3 h-3 rounded-full bg-secondary-200 border border-dashed border-secondary-400"></div>
                <span className="text-secondary-600">Goal Limit</span>
              </div>
            </div>
          </div>

          <div className="h-64 flex items-end justify-between gap-2 sm:gap-4">
            {weeklyData.map((day, index) => {
              const heightPercent = Math.min((day.calories / 2500) * 100, 100);
              const goalPercent = (day.goal / 2500) * 100;
              
              return (
                <div key={index} className="flex-1 flex flex-col items-center group relative">
                  {/* Tooltip */}
                  <div className="absolute -top-12 opacity-0 group-hover:opacity-100 transition-opacity bg-secondary-900 text-white text-xs py-1 px-2 rounded pointer-events-none whitespace-nowrap z-10">
                    {day.calories} / {day.goal} kcal
                  </div>

                  {/* Goal Line Indicator */}
                  <div 
                    className="absolute w-full border-t-2 border-dashed border-secondary-300 z-0"
                    style={{ bottom: `${goalPercent}%` }}
                  />

                  {/* Bar */}
                  <div 
                    className={`w-full max-w-[40px] rounded-t-lg transition-all duration-500 relative z-0 ${
                      day.current ? 'bg-primary-600' : 
                      day.over ? 'bg-red-400' : 'bg-primary-200 hover:bg-primary-300'
                    }`}
                    style={{ height: `${heightPercent}%` }}
                  />
                  
                  <div className={`mt-3 text-xs font-medium ${day.current ? 'text-primary-700' : 'text-secondary-500'}`}>
                    {day.day}
                  </div>
                </div>
              );
            })}
          </div>
        </div>

        {/* Detailed Macros & Nutrients */}
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
          {/* Macros */}
          <div className="bg-white rounded-2xl p-6 border border-secondary-100 shadow-sm">
            <h3 className="text-lg font-bold text-secondary-900 mb-6">Macro Distribution</h3>
            <div className="space-y-6">
              {macros.map((macro) => (
                <div key={macro.name}>
                  <div className="flex justify-between items-end mb-2">
                    <div>
                      <span className="font-semibold text-secondary-900">{macro.name}</span>
                      <span className={`ml-2 text-xs font-bold px-2 py-0.5 rounded-full bg-secondary-100 ${macro.text}`}>
                        {macro.status}
                      </span>
                    </div>
                    <div className="text-sm">
                      <span className="font-bold text-secondary-900">{macro.current}</span>
                      <span className="text-secondary-500"> / {macro.goal}{macro.unit}</span>
                    </div>
                  </div>
                  <div className="h-3 bg-secondary-100 rounded-full overflow-hidden">
                    <div 
                      className={`h-full rounded-full ${macro.color}`} 
                      style={{ width: `${(macro.current / macro.goal) * 100}%` }}
                    />
                  </div>
                </div>
              ))}
            </div>
          </div>

          {/* Micro Nutrients */}
          <div className="bg-white rounded-2xl p-6 border border-secondary-100 shadow-sm">
            <div className="flex justify-between items-center mb-6">
              <h3 className="text-lg font-bold text-secondary-900">Micro Nutrients</h3>
              <button className="text-primary-600 hover:text-primary-700 text-sm font-medium flex items-center">
                View All <ChevronRight size={16} />
              </button>
            </div>
            
            <div className="grid grid-cols-2 gap-4">
              {nutrients.map((nutrient) => (
                <div key={nutrient.name} className="p-4 rounded-xl bg-secondary-50 border border-secondary-100">
                  <div className="text-secondary-500 text-sm mb-1">{nutrient.name}</div>
                  <div className="flex items-end gap-1 mb-2">
                    <span className="text-xl font-bold text-secondary-900">{nutrient.current}</span>
                    <span className="text-xs text-secondary-500 mb-1">{nutrient.unit}</span>
                  </div>
                  <div className="w-full bg-secondary-200 rounded-full h-1.5">
                    <div 
                      className="bg-secondary-600 h-1.5 rounded-full" 
                      style={{ width: `${nutrient.percent}%` }}
                    />
                  </div>
                </div>
              ))}
            </div>

            <div className="mt-6 p-4 bg-blue-50 rounded-xl flex gap-3 items-start">
              <Info className="text-blue-600 shrink-0 mt-0.5" size={18} />
              <div>
                <h4 className="font-bold text-blue-900 text-sm">Hydration Tip</h4>
                <p className="text-blue-700 text-xs mt-1">
                  You're halfway to your water goal! Drink a glass of water before your next meal to stay hydrated.
                </p>
              </div>
            </div>
          </div>
        </div>
      </div>

      {/* Plan Selection Modal */}
      <PlanSelectionModal
        isOpen={showPlanModal}
        onClose={() => setShowPlanModal(false)}
        currentPlan={userPlan}
        onSave={handlePlanUpdate}
      />
    </div>
  );
};

export default Analysis;
