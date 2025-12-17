import { useState } from 'react';
import { useOnboardingStore } from '@/store';
import { Utensils, Clock, Droplets } from 'lucide-react';

const OnboardingStage3 = () => {
  const { stage3Data, setStage3, prevStep } = useOnboardingStore();
  
  const [formData, setFormData] = useState(stage3Data);

  const cookingFrequencies = [
    'Mostly Cook at Home',
    'Cook 50% / Eat out 50%',
    'Mostly Eat Out / Order'
  ];

  const timeConstraintOptions = [
    'Morning (Breakfast/Commute)',
    'Lunch (Midday rush)',
    'Evening (Dinner/Late work)'
  ];

  const hydrationLevels = [
    'Less than 1L',
    '1-2L',
    '2-3L',
    '3L+'
  ];

  const handleChange = (field, value) => {
    setFormData(prev => ({ ...prev, [field]: value }));
  };

  const toggleTimeConstraint = (constraint) => {
    const current = formData.time_constraints || [];
    const updated = current.includes(constraint)
      ? current.filter(c => c !== constraint)
      : [...current, constraint];
    handleChange('time_constraints', updated);
  };

  const handleSubmit = () => {
    setStage3(formData);
    // The parent Onboarding component will handle final submission
  };

  const isValid = formData.meal_frequency && formData.cooking_frequency && formData.hydration_level;

  return (
    <div className="space-y-8">
      <div>
        <h2 className="text-2xl font-bold text-gray-900 mb-2">Food Habits and Lifestyle</h2>
        <p className="text-gray-600">Tell us about your daily eating patterns</p>
      </div>

      {/* Meal Frequency */}
      <div>
        <label className="block text-sm font-semibold text-gray-700 mb-3">
          How many times a day do you typically eat? *
        </label>
        <div className="flex items-center gap-4">
          <Utensils className="w-5 h-5 text-gray-400" />
          <input
            type="range"
            min="1"
            max="6"
            value={formData.meal_frequency || 3}
            onChange={(e) => handleChange('meal_frequency', parseInt(e.target.value))}
            className="flex-1 h-2 bg-gray-200 rounded-lg appearance-none cursor-pointer accent-green-600"
          />
          <span className="text-2xl font-bold text-green-600 w-12 text-center">
            {formData.meal_frequency || 3}
          </span>
        </div>
        <div className="flex justify-between text-xs text-gray-500 mt-2 px-1">
          <span>1 meal</span>
          <span>6+ meals</span>
        </div>
      </div>

      {/* Cooking Frequency */}
      <div>
        <label className="block text-sm font-semibold text-gray-700 mb-3">
          How often do you cook vs. eat out? *
        </label>
        <div className="space-y-2">
          {cookingFrequencies.map((frequency) => (
            <button
              key={frequency}
              type="button"
              onClick={() => handleChange('cooking_frequency', frequency)}
              className={`w-full text-left px-4 py-3 rounded-lg border-2 transition-all ${
                formData.cooking_frequency === frequency
                  ? 'border-green-500 bg-green-50'
                  : 'border-gray-200 hover:border-green-200 hover:bg-gray-50'
              }`}
            >
              <span className={`text-sm font-medium ${
                formData.cooking_frequency === frequency ? 'text-green-700' : 'text-gray-700'
              }`}>
                {frequency}
              </span>
            </button>
          ))}
        </div>
      </div>

      {/* Time Constraints */}
      <div>
        <label className="block text-sm font-semibold text-gray-700 mb-3">
          <Clock className="inline w-4 h-4 mr-1" />
          When are you usually the busiest?
        </label>
        <p className="text-xs text-gray-500 mb-3">Select times when healthy options are hardest to find</p>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-2">
          {timeConstraintOptions.map((constraint) => (
            <label
              key={constraint}
              className="flex items-center gap-2 px-4 py-2.5 rounded-lg border border-gray-200 hover:bg-gray-50 cursor-pointer"
            >
              <input
                type="checkbox"
                checked={(formData.time_constraints || []).includes(constraint)}
                onChange={() => toggleTimeConstraint(constraint)}
                className="w-4 h-4 text-green-600 border-gray-300 rounded focus:ring-green-500"
              />
              <span className="text-sm text-gray-700">{constraint}</span>
            </label>
          ))}
        </div>
      </div>

      {/* Hydration */}
      <div>
        <label className="block text-sm font-semibold text-gray-700 mb-3">
          <Droplets className="inline w-4 h-4 mr-1" />
          How much water do you drink daily? *
        </label>
        <div className="grid grid-cols-2 md:grid-cols-4 gap-3">
          {hydrationLevels.map((level) => (
            <button
              key={level}
              type="button"
              onClick={() => handleChange('hydration_level', level)}
              className={`px-4 py-3 rounded-lg border-2 transition-all ${
                formData.hydration_level === level
                  ? 'border-blue-500 bg-blue-50'
                  : 'border-gray-200 hover:border-blue-200 hover:bg-gray-50'
              }`}
            >
              <span className={`text-sm font-semibold ${
                formData.hydration_level === level ? 'text-blue-700' : 'text-gray-700'
              }`}>
                {level}
              </span>
            </button>
          ))}
        </div>
      </div>

      {/* Summary Card */}
      <div className="bg-green-50 border border-green-200 rounded-xl p-6">
        <h3 className="font-semibold text-green-900 mb-3">🎯 Your Lifestyle Summary</h3>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-3 text-sm">
          <div>
            <span className="text-gray-600">Meals per day:</span>
            <span className="font-semibold text-gray-900 ml-2">{formData.meal_frequency || 3}</span>
          </div>
          <div>
            <span className="text-gray-600">Cooking frequency:</span>
            <span className="font-semibold text-gray-900 ml-2">{formData.cooking_frequency || 'Not selected'}</span>
          </div>
          <div>
            <span className="text-gray-600">Busy times:</span>
            <span className="font-semibold text-gray-900 ml-2">
              {(formData.time_constraints || []).length || 'None'}
            </span>
          </div>
          <div>
            <span className="text-gray-600">Daily water:</span>
            <span className="font-semibold text-gray-900 ml-2">{formData.hydration_level || 'Not selected'}</span>
          </div>
        </div>
      </div>

      {/* Navigation */}
      <div className="flex justify-between pt-4">
        <button
          onClick={prevStep}
          className="px-8 py-3 rounded-lg font-semibold text-gray-700 bg-gray-100 hover:bg-gray-200 transition-all"
        >
          ← Back
        </button>
        <button
          onClick={handleSubmit}
          disabled={!isValid}
          className={`px-8 py-3 rounded-lg font-semibold transition-all ${
            isValid
              ? 'bg-green-600 text-white hover:bg-green-700 shadow-lg hover:shadow-xl'
              : 'bg-gray-300 text-gray-500 cursor-not-allowed'
          }`}
        >
          Complete Onboarding ✓
        </button>
      </div>
    </div>
  );
};

export default OnboardingStage3;
