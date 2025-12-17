// DEPRECATED: This utility is replaced by utils/audio.js for NutriVoice
import { create } from 'zustand';
import { persist } from 'zustand/middleware';
import voiceManager from '@/utils/voice';
import { translate, LANGUAGES } from '@/utils/translation';
import classifyIntent from '@/utils/intentClassifier';
import executeVoiceAction from '@/utils/voiceActions';
import wakeWordDetector from '@/utils/wakeWordDetector';
import enhanceWithPersonality from '@/utils/voicePersonality';

export const useVoiceStore = create(
  persist(
    (set, get) => ({
  isListening: false,
  isSpeaking: false,
  isInterfaceOpen: false, // Control interface visibility
  currentLanguage: 'en-US',
  autoTranslate: false,
  autoSpeak: false,

  // Voice settings
  voiceSettings: {
    activationMethod: 'both', // 'tap' | 'voice' | 'both'
    wakeWordEnabled: false,
    selectedVoice: null,
    personality: 'receptionist', // 'receptionist' | 'waiter' | 'casual'
    speechRate: 1.0,
    pitch: 1.0
  },

  // Toggle interface
  setInterfaceOpen: (isOpen) => set({ isInterfaceOpen: isOpen }),
  transcript: { final: '', interim: '' },
  conversationHistory: [], // Array of { text, sender: 'user'|'ai', timestamp }
  error: null,

  // Intent processing state
  currentIntent: null,
  actionInProgress: false,
  lastActionResult: null,

  // Add message to history
  addTranscript: (text, sender = 'user') => set((state) => ({
    conversationHistory: [
      ...state.conversationHistory,
      { text, sender, timestamp: new Date().toISOString() }
    ]
  })),

  // Clear history
  clearTranscript: () => set({ conversationHistory: [] }),

  // Process voice command with intent classification
  processCommand: async (text, user) => {
    if (!text) return;

    set({ actionInProgress: true, error: null });

    try {
      // 1. Classify intent
      const { intent, entities, confidence } = await classifyIntent(text);
      set({ currentIntent: { intent, entities, confidence } });

      console.log('Classified intent:', intent, 'Entities:', entities, 'Confidence:', confidence);

      // 2. Execute action
      const result = await executeVoiceAction(intent, entities, user, text);
      set({ lastActionResult: result, actionInProgress: false });

      // 3. Enhance response with personality
      const personality = get().voiceSettings.personality;
      let enhancedMessage = result.message;
      
      if (result.success) {
        enhancedMessage = enhanceWithPersonality(result.message, personality, 'success');
      } else if (result.requiresClarification) {
        enhancedMessage = enhanceWithPersonality(result.message, personality, 'default');
      } else {
        enhancedMessage = enhanceWithPersonality(result.message, personality, 'error');
      }

      // 4. Speak response if available
      if (enhancedMessage) {
        await get().speak(enhancedMessage);
      }

      return result;
    } catch (error) {
      console.error('Command processing error:', error);
      set({ actionInProgress: false, error: error.message });
      
      const personality = get().voiceSettings.personality;
      const errorMsg = enhanceWithPersonality(
        'I had trouble processing that command. Please try again.',
        personality,
        'error'
      );
      await get().speak(errorMsg);
      
      return {
        success: false,
        message: 'Command processing failed',
        error: error.message
      };
    }
  },

  // Select best natural voice
  selectBestVoice: () => {
    const voices = window.speechSynthesis.getVoices();
    
    // Priority order for natural voices
    const priorityPatterns = [
      /google.*neural/i,      // Google Neural voices (best)
      /google.*premium/i,     // Google Premium voices
      /google.*us|google.*uk/i, // Google standard US/UK
      /microsoft.*natural/i,  // Microsoft Natural voices
      /enhanced/i,            // Enhanced voices
      /premium/i,             // Premium voices
      /female/i,              // Female voices (warmer for customer service)
    ];

    // Try each pattern in order
    for (const pattern of priorityPatterns) {
      const match = voices.find(v => pattern.test(v.name) && v.lang.startsWith('en'));
      if (match) {
        set((state) => ({
          voiceSettings: { ...state.voiceSettings, selectedVoice: match.name }
        }));
        console.log('Selected natural voice:', match.name);
        return match;
      }
    }

    // Fallback to first English voice
    const fallback = voices.find(v => v.lang.startsWith('en'));
    if (fallback) {
      set((state) => ({
        voiceSettings: { ...state.voiceSettings, selectedVoice: fallback.name }
      }));
    }
    return fallback;
  },

  // Update voice settings
  updateVoiceSettings: (settings) => set((state) => ({
    voiceSettings: { ...state.voiceSettings, ...settings }
  })),

  // Start wake word listener
  startWakeWordListener: () => {
    const { voiceSettings } = get();
    
    if (!voiceSettings.wakeWordEnabled) {
      console.log('Wake word is disabled in settings');
      return;
    }

    wakeWordDetector.start(() => {
      console.log('Wake word detected! Opening interface...');
      set({ isInterfaceOpen: true });
      
      // Optional: Speak greeting
      const personality = get().voiceSettings.personality;
      const greeting = enhanceWithPersonality('', personality, 'greeting');
      get().speak(greeting);
      
      // Start listening for command
      setTimeout(() => {
        get().startListening();
      }, 500);
    });
  },

  // Stop wake word listener
  stopWakeWordListener: () => {
    wakeWordDetector.stop();
  },

  // Set language
  setLanguage: (language) => set({ currentLanguage: language }),

  // Toggle auto translate
  toggleAutoTranslate: () => set((state) => ({ autoTranslate: !state.autoTranslate })),

  // Toggle auto speak
  toggleAutoSpeak: () => set((state) => ({ autoSpeak: !state.autoSpeak })),

  // Start voice recognition
  startListening: async () => {
    const { currentLanguage } = get();
    set({ isListening: true, error: null });

    // Set up event listeners
    voiceManager.on('transcript', (data) => {
      set({ transcript: data });
    });

    try {
      const langCode = LANGUAGES[currentLanguage]?.code || 'en';
      const finalText = await voiceManager.listen({ language: currentLanguage });
      set({ isListening: false, transcript: { final: finalText, interim: '' } });
      
      // Add to history
      if (finalText) {
        get().addTranscript(finalText, 'user');
        
        // Process the command with intent classification
        const user = null; // TODO: Get user from auth store
        await get().processCommand(finalText, user);
      }
      
      return finalText;
    } catch (error) {
      set({ isListening: false, error: error.message });
      throw error;
    }
  },

  // Stop listening
  stopListening: () => {
    voiceManager.stopListening();
    set({ isListening: false });
  },

  // Speak text
  speak: async (text) => {
    const { currentLanguage, voiceSettings } = get();
    set({ isSpeaking: true, error: null });

    try {
      // Use custom voice settings
      const options = {
        language: currentLanguage,
        rate: voiceSettings.speechRate || 1.0,
        pitch: voiceSettings.pitch || 1.0,
        voice: voiceSettings.selectedVoice || null
      };

      await voiceManager.speak(text, options);
      set({ isSpeaking: false });
      
      // Add to history
      get().addTranscript(text, 'ai');
    } catch (error) {
      set({ isSpeaking: false, error: error.message });
      throw error;
    }
  },

  // Stop speaking
  stopSpeaking: () => {
    voiceManager.stop();
    set({ isSpeaking: false });
  },

  // Translate text
  translateText: async (text, toLang) => {
    const { currentLanguage } = get();
    const fromLang = LANGUAGES[currentLanguage]?.code || 'en';
    const targetLang = LANGUAGES[toLang]?.code || LANGUAGES[currentLanguage]?.code || 'en';

    try {
      const translated = await translate(text, fromLang, targetLang);
      return translated;
    } catch (error) {
      set({ error: error.message });
      return text;
    }
  },

  reset: () => set({
    isListening: false,
    isSpeaking: false,
    transcript: { final: '', interim: '' },
    error: null
  })
}),
{
  name: 'voice-settings', // persist settings
  partialize: (state) => ({ voiceSettings: state.voiceSettings }) // only persist settings
}
)
);

// Auto-select best voice on load
if (typeof window !== 'undefined') {
  // Wait for voices to load
  window.speechSynthesis.onvoiceschanged = () => {
    const store = useVoiceStore.getState();
    if (!store.voiceSettings.selectedVoice) {
      store.selectBestVoice();
    }
  };
  
  // Try immediately in case voices are already loaded
  const voices = window.speechSynthesis.getVoices();
  if (voices.length > 0) {
    const store = useVoiceStore.getState();
    if (!store.voiceSettings.selectedVoice) {
      store.selectBestVoice();
    }
  }
}
