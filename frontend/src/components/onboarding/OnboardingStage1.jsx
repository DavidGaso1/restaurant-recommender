import { useState } from 'react';
import { useOnboardingStore } from '@/store';
import { Activity, Target, TrendingDown, Heart } from 'lucide-react';

const OnboardingStage1 = () => {
  const { stage1Data, setStage1, nextStep } = useOnboardingStore();
  
  const [formData, setFormData] = useState(stage1Data);

  const healthGoals = [
    { value: 'Lose Weight / Body Fat', icon: TrendingDown, label: 'Lose Weight / Body Fat' },
    { value: 'Maintain Current Weight', icon: Target, label: 'Maintain Current Weight' },
    { value: 'Gain Muscle / Weight', icon: Activity, label: 'Gain Muscle / Weight' },
    { value: 'Eat Healthier & Improve Energy', icon: Heart, label: 'Eat Healthier & Improve Energy' }
  ];

  const activityLevels = [
    { value: 'Sedentary', label: 'Sedentary (little to no exercise)' },
    { value: 'Lightly Active', label: 'Lightly Active (1-3 times/week)' },
    { value: 'Moderately Active', label: 'Moderately Active (3-5 times/week)' },
    { value: 'Very Active', label: 'Very Active (6-7 times/week)' }
  ];

  const healthConditionOptions = [
    'Diabetes Type 1',
    'Diabetes Type 2',
    'High Blood Pressure',
    'High Cholesterol',
    'Thyroid Issues',
    'Anemia / Iron Deficiency',
    'Kidney Disease'
  ];

  const handleChange = (field, value) => {
    setFormData(prev => ({ ...prev, [field]: value }));
  };

  const toggleHealthCondition = (condition) => {
    const current = formData.health_conditions || [];
    const updated = current.includes(condition)
      ? current.filter(c => c !== condition)
      : [...current, condition];
    handleChange('health_conditions', updated);
  };

  const handleNext = () => {
    setStage1(formData);
    nextStep();
  };

  const isValid = formData.health_goal && formData.current_weight && 
                  formData.target_weight && formData.height && formData.activity_level;

  return (
    <div className="space-y-8">
      <div>
        <h2 className="text-2xl font-bold text-gray-900 mb-2">Goals and General Health</h2>
        <p className="text-gray-600">Let's understand your health objectives and current state</p>
      </div>

      {/* Health Goal */}
      <div>
        <label className="block text-sm font-semibold text-gray-700 mb-3">
          What is your primary health goal? *
        </label>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
          {healthGoals.map(({ value, icon: Icon, label }) => (
            <button
              key={value}
              type="button"
              onClick={() => handleChange('health_goal', value)}
              className={`flex items-center gap-3 p-4 rounded-xl border-2 transition-all ${
                formData.health_goal === value
                  ? 'border-green-500 bg-green-50'
                  : 'border-gray-200 hover:border-green-200 hover:bg-gray-50'
              }`}
            >
              <Icon className={`w-5 h-5 ${formData.health_goal === value ? 'text-green-600' : 'text-gray-400'}`} />
              <span className={`text-sm font-medium ${formData.health_goal === value ? 'text-green-700' : 'text-gray-700'}`}>
                {label}
              </span>
            </button>
          ))}
        </div>
      </div>

      {/* Body Metrics */}
      <div>
        <label className="block text-sm font-semibold text-gray-700 mb-3">
          Your Body Metrics *
        </label>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          <div>
            <label className="block text-xs text-gray-600 mb-1">Current Weight (kg)</label>
            <input
              type="number"
              value={formData.current_weight}
              onChange={(e) => handleChange('current_weight', parseFloat(e.target.value))}
              placeholder="75.5"
              className="w-full px-4 py-2.5 border border-gray-300 rounded-lg focus:ring-2 focus:ring-green-500 focus:border-transparent"
            />
          </div>
          <div>
            <label className="block text-xs text-gray-600 mb-1">Target Weight (kg)</label>
            <input
              type="number"
              value={formData.target_weight}
              onChange={(e) => handleChange('target_weight', parseFloat(e.target.value))}
              placeholder="68.0"
              className="w-full px-4 py-2.5 border border-gray-300 rounded-lg focus:ring-2 focus:ring-green-500 focus:border-transparent"
            />
          </div>
          <div>
            <label className="block text-xs text-gray-600 mb-1">Height (cm)</label>
            <input
              type="number"
              value={formData.height}
              onChange={(e) => handleChange('height', parseFloat(e.target.value))}
              placeholder="170"
              className="w-full px-4 py-2.5 border border-gray-300 rounded-lg focus:ring-2 focus:ring-green-500 focus:border-transparent"
            />
          </div>
        </div>
      </div>

      {/* Activity Level */}
      <div>
        <label className="block text-sm font-semibold text-gray-700 mb-3">
          How physically active are you? *
        </label>
        <div className="space-y-2">
          {activityLevels.map(({ value, label }) => (
            <button
              key={value}
              type="button"
              onClick={() => handleChange('activity_level', value)}
              className={`w-full text-left px-4 py-3 rounded-lg border-2 transition-all ${
                formData.activity_level === value
                  ? 'border-green-500 bg-green-50'
                  : 'border-gray-200 hover:border-green-200 hover:bg-gray-50'
              }`}
            >
              <span className={`text-sm font-medium ${formData.activity_level === value ? 'text-green-700' : 'text-gray-700'}`}>
                {label}
              </span>
            </button>
          ))}
        </div>
      </div>

      {/* Health Conditions */}
      <div>
        <label className="block text-sm font-semibold text-gray-700 mb-3">
          Do you have any health issues or chronic conditions?
        </label>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-2">
          {healthConditionOptions.map((condition) => (
            <label
              key={condition}
              className="flex items-center gap-2 px-4 py-2.5 rounded-lg border border-gray-200 hover:bg-gray-50 cursor-pointer"
            >
              <input
                type="checkbox"
                checked={(formData.health_conditions || []).includes(condition)}
                onChange={() => toggleHealthCondition(condition)}
                className="w-4 h-4 text-green-600 border-gray-300 rounded focus:ring-green-500"
              />
              <span className="text-sm text-gray-700">{condition}</span>
            </label>
          ))}
        </div>
      </div>

      {/* Next Button */}
      <div className="flex justify-end pt-4">
        <button
          onClick={handleNext}
          disabled={!isValid}
          className={`px-8 py-3 rounded-lg font-semibold transition-all ${
            isValid
              ? 'bg-green-600 text-white hover:bg-green-700 shadow-lg hover:shadow-xl'
              : 'bg-gray-300 text-gray-500 cursor-not-allowed'
          }`}
        >
          Next: Dietary Preferences →
        </button>
      </div>
    </div>
  );
};

export default OnboardingStage1;
