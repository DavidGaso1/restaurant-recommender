import React, { useState } from 'react';
import { X, Check } from 'lucide-react';

const PlanSelectionModal = ({ isOpen, onClose, currentPlan, onSave }) => {
  const [selectedPlan, setSelectedPlan] = useState(currentPlan || {
    type: 'High Protein & Low Carb',
    dailyCalories: 2000,
    goal: 'Weight Loss'
  });

  const planTypes = [
    { id: 'high_protein_low_carb', name: 'High Protein & Low Carb', description: 'Build muscle while cutting carbs' },
    { id: 'keto', name: 'Ketogenic', description: 'Very low carb, high fat' },
    { id: 'balanced', name: 'Balanced Diet', description: 'Moderate macros for maintenance' },
    { id: 'vegan', name: 'Plant-Based Vegan', description: 'No animal products' },
    { id: 'mediterranean', name: 'Mediterranean', description: 'Heart-healthy traditional diet' },
    { id: 'paleo', name: 'Paleo', description: 'Whole foods, no processed items' },
  ];

  const goals = ['Weight Loss', 'Muscle Gain', 'Weight Gain', 'Maintenance', 'Health & Wellness'];

  const handleSave = () => {
    onSave(selectedPlan);
    onClose();
  };

  if (!isOpen) return null;

  return (
    <div className="fixed inset-0 bg-black/50 flex items-center justify-center z-50 p-4">
      <div className="bg-white rounded-2xl max-w-2xl w-full max-h-[90vh] overflow-y-auto">
        {/* Header */}
        <div className="sticky top-0 bg-white border-b border-secondary-200 p-6 flex justify-between items-center">
          <h2 className="text-2xl font-bold text-secondary-900">Change Diet Plan</h2>
          <button onClick={onClose} className="p-2 hover:bg-secondary-100 rounded-full transition-colors">
            <X size={24} className="text-secondary-500" />
          </button>
        </div>

        {/* Content */}
        <div className="p-6 space-y-6">
          {/* Goal Selection */}
          <div>
            <h3 className="text-lg font-bold text-secondary-900 mb-3">Health Goal</h3>
            <div className="grid grid-cols-2 gap-3">
              {goals.map(goal => (
                <button
                  key={goal}
                  onClick={() => setSelectedPlan({ ...selectedPlan, goal })}
                  className={`p-4 rounded-xl border-2 transition-all ${
                    selectedPlan.goal === goal
                      ? 'border-primary-600 bg-primary-50'
                      : 'border-secondary-200 hover:border-primary-300'
                  }`}
                >
                  <div className="flex items-center justify-between">
                    <span className="font-semibold text-secondary-900">{goal}</span>
                    {selectedPlan.goal === goal && <Check size={20} className="text-primary-600" />}
                  </div>
                </button>
              ))}
            </div>
          </div>

          {/* Plan Type Selection */}
          <div>
            <h3 className="text-lg font-bold text-secondary-900 mb-3">Diet Plan</h3>
            <div className="space-y-2">
              {planTypes.map(plan => (
                <button
                  key={plan.id}
                  onClick={() => setSelectedPlan({ ...selectedPlan, type: plan.name })}
                  className={`w-full p-4 rounded-xl border-2 transition-all text-left ${
                    selectedPlan.type === plan.name
                      ? 'border-primary-600 bg-primary-50'
                      : 'border-secondary-200 hover:border-primary-300'
                  }`}
                >
                  <div className="flex items-center justify-between">
                    <div>
                      <div className="font-semibold text-secondary-900">{plan.name}</div>
                      <div className="text-sm text-secondary-500 mt-1">{plan.description}</div>
                    </div>
                    {selectedPlan.type === plan.name && <Check size={20} className="text-primary-600" />}
                  </div>
                </button>
              ))}
            </div>
          </div>

          {/* Calorie Target */}
          <div>
            <h3 className="text-lg font-bold text-secondary-900 mb-3">Daily Calorie Target</h3>
            <div className="flex items-center gap-4">
              <input
                type="range"
                min="1200"
                max="3500"
                step="50"
                value={selectedPlan.dailyCalories}
                onChange={(e) => setSelectedPlan({ ...selectedPlan, dailyCalories: parseInt(e.target.value) })}
                className="flex-1"
              />
              <div className="min-w-[100px] text-right">
                <span className="text-2xl font-bold text-primary-600">{selectedPlan.dailyCalories}</span>
                <span className="text-sm text-secondary-500 ml-1">kcal</span>
              </div>
            </div>
            <div className="flex justify-between text-xs text-secondary-500 mt-2">
              <span>1,200 kcal</span>
              <span>3,500 kcal</span>
            </div>
          </div>

          {/* Summary */}
          <div className="bg-secondary-50 rounded-xl p-4">
            <h4 className="font-bold text-secondary-900 mb-2">Plan Summary</h4>
            <div className="space-y-1 text-sm">
              <p><span className="text-secondary-600">Goal:</span> <span className="font-semibold text-secondary-900">{selectedPlan.goal}</span></p>
              <p><span className="text-secondary-600">Plan:</span> <span className="font-semibold text-secondary-900">{selectedPlan.type}</span></p>
              <p><span className="text-secondary-600">Daily Calories:</span> <span className="font-semibold text-secondary-900">{selectedPlan.dailyCalories} kcal</span></p>
            </div>
          </div>
        </div>

        {/* Footer */}
        <div className="sticky bottom-0 bg-white border-t border-secondary-200 p-6 flex gap-3">
          <button
            onClick={onClose}
            className="flex-1 btn btn-secondary"
          >
            Cancel
          </button>
          <button
            onClick={handleSave}
            className="flex-1 btn btn-primary"
          >
            Save Plan
          </button>
        </div>
      </div>
    </div>
  );
};

export default PlanSelectionModal;
