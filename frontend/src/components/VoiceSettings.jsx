import React, { useState, useEffect } from 'react';
import { useVoiceStore } from '@/stores/voice';
import { Mic, Volume2, Zap, Settings as SettingsIcon } from 'lucide-react';
import toast from 'react-hot-toast';

const VoiceSettings = () => {
  const { 
    voiceSettings, 
    updateVoiceSettings, 
    selectBestVoice,
    startWakeWordListener,
    stopWakeWordListener
  } = useVoiceStore();

  const [availableVoices, setAvailableVoices] = useState([]);

  useEffect(() => {
    // Load available voices
    const loadVoices = () => {
      const voices = window.speechSynthesis.getVoices();
      const englishVoices = voices.filter(v => v.lang.startsWith('en'));
      setAvailableVoices(englishVoices);
    };

    loadVoices();
    window.speechSynthesis.onvoiceschanged = loadVoices;

    return () => {
      window.speechSynthesis.onvoiceschanged = null;
    };
  }, []);

  const handleActivationMethodChange = (method) => {
    updateVoiceSettings({ activationMethod: method });
    toast.success("Activation method updated");
  };

  const handleWakeWordToggle = (enabled) => {
    updateVoiceSettings({ wakeWordEnabled: enabled });
    
    if (enabled) {
      startWakeWordListener();
      toast.success("Wake word listening enabled");
    } else {
      stopWakeWordListener();
      toast.success("Wake word listening disabled");
    }
  };

  const handleVoiceChange = (voiceName) => {
    updateVoiceSettings({ selectedVoice: voiceName });
    toast.success("Voice updated");
  };

  const handlePersonalityChange = (personality) => {
    updateVoiceSettings({ personality });
    toast.success(`Personality set to ${personality}`);
  };

  const handleRateChange = (e) => {
    updateVoiceSettings({ speechRate: parseFloat(e.target.value) });
  };

  const handlePitchChange = (e) => {
    updateVoiceSettings({ pitch: parseFloat(e.target.value) });
  };

  return (
    <div className="space-y-6">
      <div>
        <h3 className="text-lg font-semibold text-gray-900 mb-4 flex items-center gap-2">
          <Mic className="text-primary-600" size={20} />
          Voice Assistant Settings
        </h3>
      </div>

      {/* Activation Method */}
      <div className="bg-white rounded-lg border border-gray-200 p-6">
        <h4 className="font-medium text-gray-900 mb-3 flex items-center gap-2">
          <Zap size={18} />
          Activation Method
        </h4>
        <p className="text-sm text-gray-500 mb-4">
          Choose how to activate the voice assistant
        </p>
        
        <div className="space-y-3">
          {[
            { value: 'tap', label: 'Tap Only', desc: 'Click the microphone button to start' },
            { value: 'voice', label: 'Voice Only', desc: 'Say "Hey NutriDine" to activate' },
            { value: 'both', label: 'Both', desc: 'Use either method' }
          ].map(({ value, label, desc }) => (
            <label key={value} className="flex items-start gap-3 cursor-pointer">
              <input
                type="radio"
                name="activationMethod"
                value={value}
                checked={voiceSettings.activationMethod === value}
                onChange={(e) => handleActivationMethodChange(e.target.value)}
                className="mt-1"
              />
              <div>
                <div className="font-medium text-gray-900">{label}</div>
                <div className="text-sm text-gray-500">{desc}</div>
              </div>
            </label>
          ))}
        </div>

        {/* Wake Word Toggle */}
        {(voiceSettings.activationMethod === 'voice' || voiceSettings.activationMethod === 'both') && (
          <div className="mt-4 pt-4 border-t border-gray-200">
            <label className="flex items-center justify-between">
              <div>
                <div className="font-medium text-gray-900">Enable Wake Word</div>
                <div className="text-sm text-gray-500">Background listening for "Hey NutriDine"</div>
              </div>
              <input
                type="checkbox"
                checked={voiceSettings.wakeWordEnabled}
                onChange={(e) => handleWakeWordToggle(e.target.checked)}
                className="toggle"
              />
            </label>
          </div>
        )}
      </div>

      {/* Voice Selection */}
      <div className="bg-white rounded-lg border border-gray-200 p-6">
        <h4 className="font-medium text-gray-900 mb-3 flex items-center gap-2">
          <Volume2 size={18} />
          Voice Quality
        </h4>
        
        <div className="space-y-4">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Voice
            </label>
            <select
              value={voiceSettings.selectedVoice || ''}
              onChange={(e) => handleVoiceChange(e.target.value)}
              className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-primary-500"
            >
              <option value="">Auto-select best voice</option>
              {availableVoices.map((voice) => (
                <option key={voice.name} value={voice.name}>
                  {voice.name} ({voice.lang})
                </option>
              ))}
            </select>
            <button
              onClick={selectBestVoice}
              className="mt-2 text-sm text-primary-600 hover:text-primary-700"
            >
              Auto-select natural voice
            </button>
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Speech Rate: {voiceSettings.speechRate.toFixed(1)}x
            </label>
            <input
              type="range"
              min="0.5"
              max="2.0"
              step="0.1"
              value={voiceSettings.speechRate}
              onChange={handleRateChange}
              className="w-full"
            />
          <div className="flex justify-between text-xs text-gray-500">
              <span>Slower</span>
              <span>Normal</span>
              <span>Faster</span>
            </div>
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Pitch: {voiceSettings.pitch.toFixed(1)}
            </label>
            <input
              type="range"
              min="0.5"
              max="2.0"
              step="0.1"
              value={voiceSettings.pitch}
              onChange={handlePitchChange}
              className="w-full"
            />
            <div className="flex justify-between text-xs text-gray-500">
              <span>Lower</span>
              <span>Normal</span>
              <span>Higher</span>
            </div>
          </div>
        </div>
      </div>

      {/* Personality */}
      <div className="bg-white rounded-lg border border-gray-200 p-6">
        <h4 className="font-medium text-gray-900 mb-3 flex items-center gap-2">
          <SettingsIcon size={18} />
          Assistant Personality
        </h4>
        <p className="text-sm text-gray-500 mb-4">
          Choose how the assistant responds to you
        </p>

        <div className="space-y-3">
          {[
            { value: 'receptionist', label: 'Receptionist', desc: 'Warm, professional, and patient' },
            { value: 'waiter', label: 'Waiter', desc: 'Attentive, helpful, and friendly' },
            { value: 'casual', label: 'Casual', desc: 'Relaxed and conversational' }
          ].map(({ value, label, desc }) => (
            <label key={value} className="flex items-start gap-3 cursor-pointer">
              <input
                type="radio"
                name="personality"
                value={value}
                checked={voiceSettings.personality === value}
                onChange={(e) => handlePersonalityChange(e.target.value)}
                className="mt-1"
              />
              <div>
                <div className="font-medium text-gray-900">{label}</div>
                <div className="text-sm text-gray-500">{desc}</div>
              </div>
            </label>
          ))}
        </div>
      </div>

      {/* Info Box */}
      <div className="bg-blue-50 border border-blue-200 rounded-lg p-4">
        <p className="text-sm text-blue-800">
          <strong>Privacy Note:</strong> Wake word detection processes audio locally on your device. 
          No voice data is sent to servers unless you explicitly give a command.
        </p>
      </div>
    </div>
  );
};

export default VoiceSettings;
