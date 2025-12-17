import { useState } from 'react';
import { useOnboardingStore } from '@/store';
import { Leaf, Fish, Drumstick, AppleIcon, X } from 'lucide-react';

const OnboardingStage2 = () => {
  const { stage2Data, setStage2, nextStep, prevStep } = useOnboardingStore();
  
  const [formData, setFormData] = useState(stage2Data);
  const [dislikedInput, setDislikedInput] = useState('');

  const dietaryStyles = [
    { value: 'Regular', label: 'Regular (No specific diet)', icon: AppleIcon },
    { value: 'Vegan', label: 'Vegan', icon: Leaf },
    { value: 'Vegetarian', label: 'Vegetarian', icon: Leaf },
    { value: 'Pescatarian', label: 'Pescatarian', icon: Fish },
    { value: 'Keto', label: 'Keto', icon: Drumstick },
    { value: 'Paleo', label: 'Paleo', icon: Drumstick },
    { value: 'Mediterranean', label: 'Mediterranean', icon: Fish }
  ];

  const allergens = [
    'Gluten / Wheat',
    'Dairy / Lactose',
    'Nuts (Peanuts, Tree Nuts)',
    'Shellfish / Fish',
    'Eggs',
    'Soy'
  ];

  const nigerianCuisines = [
    'Yoruba (e.g., Amala, Ewa Agoyin)',
    'Igbo (e.g., Abacha, Ofe Onugbu)',
    'Hausa/Fulani (e.g., Masa, Tuwo Shinkafa)',
    'Edo/Niger Delta (e.g., Banga Soup)',
    'International/Other'
  ];

  const toggleItem = (field, item) => {
    const current = formData[field] || [];
    const updated = current.includes(item)
      ? current.filter(i => i !== item)
      : [...current, item];
    setFormData(prev => ({ ...prev, [field]: updated }));
  };

  const toggleDietaryStyle = (style) => {
    const current = formData.dietary_styles || [];
    // Max 2 selections
    if (current.includes(style)) {
      setFormData(prev => ({ ...prev, dietary_styles: current.filter(s => s !== style) }));
    } else if (current.length < 2) {
      setFormData(prev => ({ ...prev, dietary_styles: [...current, style] }));
    }
  };

  const addDislikedFood = () => {
    if (dislikedInput.trim()) {
      const current = formData.disliked_foods || [];
      setFormData(prev => ({ 
        ...prev, 
        disliked_foods: [...current, dislikedInput.trim()] 
      }));
      setDislikedInput('');
    }
  };

  const removeDislikedFood = (food) => {
    const current = formData.disliked_foods || [];
    setFormData(prev => ({ 
      ...prev, 
      disliked_foods: current.filter(f => f !== food) 
    }));
  };

  const handleNext = () => {
    setStage2(formData);
    nextStep();
  };

  return (
    <div className="space-y-8">
      <div>
        <h2 className="text-2xl font-bold text-gray-900 mb-2">Diet Preferences and Restrictions</h2>
        <p className="text-gray-600">Help us personalize your food recommendations</p>
      </div>

      {/* Dietary Styles */}
      <div>
        <label className="block text-sm font-semibold text-gray-700 mb-2">
          What best describes your eating pattern? (Max 2)
        </label>
        <p className="text-xs text-gray-500 mb-3">Select up to 2 dietary styles</p>
        <div className="grid grid-cols-2 md:grid-cols-3 gap-3">
          {dietaryStyles.map(({ value, label, icon: Icon }) => {
            const isSelected = (formData.dietary_styles || []).includes(value);
            const isDisabled = !isSelected && (formData.dietary_styles || []).length >= 2;
            
            return (
              <button
                key={value}
                type="button"
                onClick={() => toggleDietaryStyle(value)}
                disabled={isDisabled}
                className={`flex items-center gap-2 p-3 rounded-lg border-2 transition-all ${
                  isSelected
                    ? 'border-green-500 bg-green-50'
                    : isDisabled
                    ? 'border-gray-200 bg-gray-100 opacity-50 cursor-not-allowed'
                    : 'border-gray-200 hover:border-green-200 hover:bg-gray-50'
                }`}
              >
                <Icon className={`w-4 h-4 ${isSelected ? 'text-green-600' : 'text-gray-400'}`} />
                <span className={`text-sm font-medium ${isSelected ? 'text-green-700' : 'text-gray-700'}`}>
                  {label}
                </span>
              </button>
            );
          })}
        </div>
      </div>

      {/* Allergies */}
      <div>
        <label className="block text-sm font-semibold text-gray-700 mb-3">
          Do you need to avoid any major allergens?
        </label>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-2">
          {allergens.map((allergen) => (
            <label
              key={allergen}
              className="flex items-center gap-2 px-4 py-2.5 rounded-lg border border-gray-200 hover:bg-gray-50 cursor-pointer"
            >
              <input
                type="checkbox"
                checked={(formData.allergies || []).includes(allergen)}
                onChange={() => toggleItem('allergies', allergen)}
                className="w-4 h-4 text-green-600 border-gray-300 rounded focus:ring-green-500"
              />
              <span className="text-sm text-gray-700">{allergen}</span>
            </label>
          ))}
        </div>
      </div>

      {/* Disliked Foods */}
      <div>
        <label className="block text-sm font-semibold text-gray-700 mb-3">
          Foods or ingredients you prefer to avoid?
        </label>
        <div className="flex gap-2 mb-3">
          <input
            type="text"
            value={dislikedInput}
            onChange={(e) => setDislikedInput(e.target.value)}
            onKeyPress={(e) => e.key === 'Enter' && (e.preventDefault(), addDislikedFood())}
            placeholder="e.g., Red meat, Spicy food"
            className="flex-1 px-4 py-2.5 border border-gray-300 rounded-lg focus:ring-2 focus:ring-green-500 focus:border-transparent"
          />
          <button
            type="button"
            onClick={addDislikedFood}
            className="px- py-2.5 bg-green-600 text-white rounded-lg hover:bg-green-700 font-medium"
          >
            Add
          </button>
        </div>
        <div className="flex flex-wrap gap-2">
          {(formData.disliked_foods || []).map((food) => (
            <span
              key={food}
              className="inline-flex items-center gap-1 px-3 py-1.5 bg-red-100 text-red-700 rounded-full text-sm"
            >
              {food}
              <button
                type="button"
                onClick={() => removeDislikedFood(food)}
                className="hover:bg-red-200 rounded-full p-0.5"
              >
                <X className="w-3 h-3" />
              </button>
            </span>
          ))}
        </div>
      </div>

      {/* Favorite Cuisines */}
      <div>
        <label className="block text-sm font-semibold text-gray-700 mb-3">
          Which local Nigerian cuisines do you eat most often?
        </label>
        <div className="space-y-2">
          {nigerianCuisines.map((cuisine) => (
            <label
              key={cuisine}
              className="flex items-center gap-2 px-4 py-2.5 rounded-lg border border-gray-200 hover:bg-gray-50 cursor-pointer"
            >
              <input
                type="checkbox"
                checked={(formData.favorite_cuisines || []).includes(cuisine)}
                onChange={() => toggleItem('favorite_cuisines', cuisine)}
                className="w-4 h-4 text-green-600 border-gray-300 rounded focus:ring-green-500"
              />
              <span className="text-sm text-gray-700">{cuisine}</span>
            </label>
          ))}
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
          onClick={handleNext}
          className="px-8 py-3 rounded-lg font-semibold bg-green-600 text-white hover:bg-green-700 shadow-lg hover:shadow-xl transition-all"
        >
          Next: Lifestyle Habits →
        </button>
      </div>
    </div>
  );
};

export default OnboardingStage2;
