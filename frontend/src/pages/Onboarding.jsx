import { useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuthStore, useOnboardingStore } from '@/store';
import OnboardingStage1 from '@/components/onboarding/OnboardingStage1';
import OnboardingStage2 from '@/components/onboarding/OnboardingStage2';
import OnboardingStage3 from '@/components/onboarding/OnboardingStage3';
import { CheckCircle, Circle } from 'lucide-react';

const Onboarding = () => {
  const navigate = useNavigate();
  const { user } = useAuthStore();
  const { currentStep, isSubmitting, submitOnboarding, resetOnboarding } = useOnboardingStore();

  useEffect(() => {
    // Redirect if not logged in
    if (!user) {
      navigate('/signin');
    }
  }, [user, navigate]);

  const handleComplete = async () => {
    if (!user?.id) return;

    const result = await submitOnboarding(user.id);
    
    if (result.success) {
      // Show success message and redirect
      setTimeout(() => {
        navigate('/dashboard');
      }, 1500);
    } else {
      alert('Failed to complete onboarding. Please try again.');
    }
  };

  const steps = [
    { number: 1, title: 'Goals & Health', component: OnboardingStage1 },
    { number: 2, title: 'Diet Preferences', component: OnboardingStage2 },
    { number: 3, title: 'Lifestyle Habits', component: OnboardingStage3 }
  ];

  const CurrentStageComponent = steps[currentStep - 1].component;

  return (
    <div className="min-h-screen bg-gradient-to-br from-green-50 via-white to-blue-50">
      <div className="max-w-4xl mx-auto px-4 py-12">
        {/* Header */}
        <div className="text-center mb-8">
          <h1 className="text-4xl font-bold text-gray-900 mb-2">
            Welcome to NutriDine! 🎉
          </h1>
          <p className="text-lg text-gray-600">
            Let's personalize your experience in just 3 steps
          </p>
        </div>

        {/* Progress Bar */}
        <div className="mb-12">
          <div className="flex items-center justify-between mb-4">
            {steps.map((step, index) => (
              <div key={step.number} className="flex items-center flex-1">
                <div className="flex flex-col items-center">
                  <div
                    className={`w-12 h-12 rounded-full flex items-center justify-center font-bold transition-all ${
                      currentStep > step.number
                        ? 'bg-green-600 text-white'
                        : currentStep === step.number
                        ? 'bg-green-600 text-white ring-4 ring-green-200'
                        : 'bg-gray-200 text-gray-500'
                    }`}
                  >
                    {currentStep > step.number ? (
                      <CheckCircle className="w-6 h-6" />
                    ) : (
                      <span>{step.number}</span>
                    )}
                  </div>
                  <span className={`text-xs mt-2 font-medium ${
                    currentStep === step.number ? 'text-green-700' : 'text-gray-500'
                  }`}>
                    {step.title}
                  </span>
                </div>
                {index < steps.length - 1 && (
                  <div
                    className={`flex-1 h-1 mx-4 rounded-full transition-all ${
                      currentStep > step.number ? 'bg-green-600' : 'bg-gray-200'
                    }`}
                  />
                )}
              </div>
            ))}
          </div>
        </div>

        {/* Main Content */}
        <div className="bg-white rounded-2xl shadow-xl p-8 md:p-12">
          {isSubmitting ? (
            <div className="text-center py-12">
              <div className="inline-block animate-spin rounded-full h-12 w-12 border-4 border-green-600 border-t-transparent mb-4"></div>
              <p className="text-lg font-semibold text-gray-700">Completing your profile...</p>
              <p className="text-sm text-gray-500 mt-2">Please wait while we set everything up</p>
            </div>
          ) : (
            <div>
              {currentStep === 3 ? (
                <div>
                  <CurrentStageComponent />
                  {/* Intercept the complete button to trigger submission */}
                  <div className="mt-6">
                    <button
                      onClick={handleComplete}
                      className="w-full px-8 py-4 rounded-lg font-bold text-lg bg-gradient-to-r from-green-600 to-blue-600 text-white hover:from-green-700 hover:to-blue-700 shadow-lg hover:shadow-xl transition-all"
                    >
                      Complete Setup & Start Exploring
                    </button>
                  </div>
                </div>
              ) : (
                <CurrentStageComponent />
              )}
            </div>
          )}
        </div>

        {/* Skip Option */}
        <div className="text-center mt-6">
          <button
            onClick={() => navigate('/dashboard')}
            className="text-sm text-gray-500 hover:text-gray-700 underline"
          >
            Skip for now (you can complete this later)
          </button>
        </div>
      </div>
    </div>
  );
};

export default Onboarding;
