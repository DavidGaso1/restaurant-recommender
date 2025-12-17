import React from 'react';
import { X, PieChart, TrendingUp, Zap, Coffee, Utensils, Moon, Sun } from 'lucide-react';

const CaloriesAnalysisModal = ({ isOpen, onClose }) => {
  if (!isOpen) return null;

  // Dummy data matching the dashboard "1,250 / 2,000 kcal"
  const totalCalories = 1250;
  const goalCalories = 2000;
  const percentage = Math.round((totalCalories / goalCalories) * 100);

  const meals = [
    { name: 'Breakfast', calories: 450, goal: 600, icon: <Coffee size={18} className="text-amber-600" />, color: 'bg-amber-500' },
    { name: 'Lunch', calories: 600, goal: 800, icon: <Sun size={18} className="text-orange-600" />, color: 'bg-orange-500' },
    { name: 'Dinner', calories: 0, goal: 600, icon: <Moon size={18} className="text-indigo-600" />, color: 'bg-indigo-500' },
    { name: 'Snacks', calories: 200, goal: 200, icon: <Utensils size={18} className="text-emerald-600" />, color: 'bg-emerald-500' },
  ];

  const macros = [
    { name: 'Protein', value: '85g', goal: '140g', percent: 60, color: 'bg-blue-500' },
    { name: 'Carbs', value: '120g', goal: '250g', percent: 48, color: 'bg-emerald-500' },
    { name: 'Fat', value: '45g', goal: '70g', percent: 64, color: 'bg-amber-500' },
  ];

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/50 backdrop-blur-sm animate-fade-in">
      <div className="bg-white rounded-3xl w-full max-w-md shadow-2xl overflow-hidden animate-scale-in">
        {/* Header */}
        <div className="bg-gradient-to-r from-primary-600 to-primary-700 p-6 text-white relative">
          <button 
            onClick={onClose}
            className="absolute top-4 right-4 p-2 bg-white/10 hover:bg-white/20 rounded-full transition-colors"
          >
            <X size={20} />
          </button>
          <h2 className="text-2xl font-bold flex items-center gap-2">
            <PieChart size={24} /> Calorie Analysis
          </h2>
          <p className="text-primary-100 mt-1">Today's nutritional breakdown</p>
        </div>

        <div className="p-6 space-y-8">
          {/* Main Stats */}
          <div className="text-center">
            <div className="inline-flex items-center justify-center w-32 h-32 rounded-full border-8 border-primary-100 relative mb-4">
              <div className="absolute inset-0 flex flex-col items-center justify-center">
                <span className="text-3xl font-bold text-primary-700">{totalCalories}</span>
                <span className="text-xs text-secondary-500 font-medium">kcal consumed</span>
              </div>
              <svg className="absolute inset-0 w-full h-full -rotate-90 transform" viewBox="0 0 100 100">
                <circle
                  cx="50"
                  cy="50"
                  r="46"
                  fill="transparent"
                  stroke="currentColor"
                  strokeWidth="8"
                  className="text-primary-600"
                  strokeDasharray={`${percentage * 2.89} 289`}
                  strokeLinecap="round"
                />
              </svg>
            </div>
            <div className="flex justify-center gap-8 text-sm">
              <div className="text-center">
                <div className="font-bold text-secondary-900">{goalCalories}</div>
                <div className="text-secondary-500">Goal</div>
              </div>
              <div className="text-center">
                <div className="font-bold text-emerald-600">{goalCalories - totalCalories}</div>
                <div className="text-secondary-500">Remaining</div>
              </div>
            </div>
          </div>

          {/* Macros */}
          <div>
            <h3 className="text-sm font-bold text-secondary-900 uppercase tracking-wider mb-4 flex items-center gap-2">
              <Zap size={16} className="text-amber-500" /> Macros
            </h3>
            <div className="grid grid-cols-3 gap-4">
              {macros.map((macro) => (
                <div key={macro.name} className="bg-secondary-50 p-3 rounded-xl text-center">
                  <div className="text-xs text-secondary-500 mb-1">{macro.name}</div>
                  <div className="font-bold text-secondary-900 mb-2">{macro.value}</div>
                  <div className="h-1.5 bg-secondary-200 rounded-full overflow-hidden">
                    <div 
                      className={`h-full rounded-full ${macro.color}`} 
                      style={{ width: `${macro.percent}%` }}
                    />
                  </div>
                </div>
              ))}
            </div>
          </div>

          {/* Meals Breakdown */}
          <div>
            <h3 className="text-sm font-bold text-secondary-900 uppercase tracking-wider mb-4 flex items-center gap-2">
              <TrendingUp size={16} className="text-primary-600" /> Meal Breakdown
            </h3>
            <div className="space-y-4">
              {meals.map((meal) => (
                <div key={meal.name} className="group">
                  <div className="flex items-center justify-between mb-2">
                    <div className="flex items-center gap-3">
                      <div className="p-2 bg-secondary-50 rounded-lg text-secondary-600 group-hover:bg-primary-50 group-hover:text-primary-600 transition-colors">
                        {meal.icon}
                      </div>
                      <div>
                        <div className="font-semibold text-secondary-900">{meal.name}</div>
                        <div className="text-xs text-secondary-500">{meal.calories} / {meal.goal} kcal</div>
                      </div>
                    </div>
                    <div className="text-sm font-bold text-secondary-700">
                      {Math.round((meal.calories / meal.goal) * 100)}%
                    </div>
                  </div>
                  <div className="h-2 bg-secondary-100 rounded-full overflow-hidden">
                    <div 
                      className={`h-full rounded-full ${meal.color} transition-all duration-500`} 
                      style={{ width: `${Math.min((meal.calories / meal.goal) * 100, 100)}%` }}
                    />
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default CaloriesAnalysisModal;
