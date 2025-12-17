import { useState, useEffect } from 'react';
import { Activity, Check, AlertTriangle, Info, Sparkles } from 'lucide-react';
import { api } from '@/api';

const FoodAnalyzer = ({ foodName, onAnalyze }) => {
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState(null);

  const analyzeFood = async () => {
    if (!foodName) return;
    
    setLoading(true);
    setError(null);
    
    try {
      const data = await api.health.analyze({
        food_name: foodName,
        analysis_depth: 'detailed'
      });
      setResult(data);
      if (onAnalyze) onAnalyze(data);
    } catch (err) {
      setError('Failed to analyze food. Please try again.');
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    if (foodName) {
      analyzeFood();
    }
  }, [foodName]);

  if (!result && !loading && !error) {
    return null; // Should not happen with auto-trigger, but safe fallback
  }

  if (loading) {
    return (
      <div className="p-6 bg-secondary-50 rounded-xl border border-secondary-100 text-center animate-pulse">
        <Activity className="mx-auto text-primary-500 mb-3 animate-spin" size={32} />
        <p className="text-secondary-600 font-medium">Analyzing nutritional profile...</p>
      </div>
    );
  }

  if (error) {
    return (
      <div className="p-4 bg-red-50 text-red-700 rounded-xl border border-red-100 flex items-center">
        <AlertTriangle className="mr-2 flex-shrink-0" size={20} />
        {error}
      </div>
    );
  }

  return (
    <div className="bg-white rounded-2xl border border-secondary-100 overflow-hidden shadow-sm animate-fade-in">
      {/* Header with Score */}
      <div className="bg-gradient-to-r from-primary-50 to-secondary-50 p-6 border-b border-secondary-100 flex justify-between items-center">
        <div>
          <h3 className="font-bold text-lg text-secondary-900 flex items-center">
            <Activity className="mr-2 text-primary-600" size={20} />
            Health Analysis
          </h3>
          <p className="text-sm text-secondary-500">AI-powered insights</p>
        </div>
        <div className="text-center">
          <div className={`text-3xl font-bold ${
            result.health_score >= 80 ? 'text-emerald-600' : 
            result.health_score >= 60 ? 'text-yellow-600' : 'text-red-600'
          }`}>
            {result.health_score}
          </div>
          <div className="text-xs font-bold uppercase tracking-wider text-secondary-400">Score</div>
        </div>
      </div>

      <div className="p-6 space-y-6">
        {/* Highlights */}
        <div>
          <h4 className="text-sm font-bold text-secondary-900 uppercase tracking-wide mb-3 flex items-center">
            <Info size={16} className="mr-2 text-blue-500" /> Highlights
          </h4>
          <ul className="space-y-2">
            {result.nutritional_highlights.map((highlight, idx) => (
              <li key={idx} className="text-sm text-secondary-700 flex items-start">
                <span className="w-1.5 h-1.5 bg-blue-400 rounded-full mt-1.5 mr-2 flex-shrink-0" />
                {highlight}
              </li>
            ))}
          </ul>
        </div>

        {/* Benefits */}
        <div>
          <h4 className="text-sm font-bold text-secondary-900 uppercase tracking-wide mb-3 flex items-center">
            <Check size={16} className="mr-2 text-emerald-500" /> Benefits
          </h4>
          <ul className="space-y-2">
            {result.health_benefits.map((benefit, idx) => (
              <li key={idx} className="text-sm text-secondary-700 flex items-start">
                <Check size={16} className="mr-2 text-emerald-500 mt-0.5 flex-shrink-0" />
                {benefit}
              </li>
            ))}
          </ul>
        </div>

        {/* Considerations */}
        {result.considerations && result.considerations.length > 0 && (
          <div>
            <h4 className="text-sm font-bold text-secondary-900 uppercase tracking-wide mb-3 flex items-center">
              <AlertTriangle size={16} className="mr-2 text-amber-500" /> Considerations
            </h4>
            <ul className="space-y-2">
              {result.considerations.map((item, idx) => (
                <li key={idx} className="text-sm text-secondary-700 flex items-start bg-amber-50 p-2 rounded-lg border border-amber-100">
                  <span className="mr-2 text-amber-500">•</span>
                  {item}
                </li>
              ))}
            </ul>
          </div>
        )}
      </div>
    </div>
  );
};

export default FoodAnalyzer;
