/**
 * Voice utilities using Web Speech API
 * Provides text-to-speech and speech-to-text functionality
 */

class VoiceManager {
  constructor() {
    this.synthesis = window.speechSynthesis;
    this.recognition = null;
    this.isListening = false;
    this.isSpeaking = false;
    this.currentUtterance = null;
    this.listeners = {};

    // Initialize Speech Recognition if available
    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
    if (SpeechRecognition) {
      this.recognition = new SpeechRecognition();
      this.recognition.continuous = false;
      this.recognition.interimResults = true;
      this.recognition.maxAlternatives = 1;
    }
  }

  /**
   * Check if browser supports speech synthesis
   */
  isSynthesisSupported() {
    return 'speechSynthesis' in window;
  }

  /**
   * Check if browser supports speech recognition
   */
  isRecognitionSupported() {
    return this.recognition !== null;
  }

  /**
   * Get available voices
   */
  getVoices() {
    return this.synthesis.getVoices();
  }

  /**
   * Speak text using text-to-speech
   * @param {string} text - Text to speak
   * @param {object} options - Voice options (voice, rate, pitch, language)
   * @returns {Promise} Resolves when speech ends
   */
  speak(text, options = {}) {
    return new Promise((resolve, reject) => {
      if (!this.isSynthesisSupported()) {
        reject(new Error('Speech synthesis not supported'));
        return;
      }

      // Cancel any ongoing speech
      this.stop();

      const utterance = new SpeechSynthesisUtterance(text);
      
      // Set options
      utterance.lang = options.language || 'en-US';
      utterance.rate = options.rate || 1.0;
      utterance.pitch = options.pitch || 1.0;
      utterance.volume = options.volume || 1.0;

      // Set voice if specified
      if (options.voice) {
        const voices = this.getVoices();
        const selectedVoice = voices.find(v => v.name === options.voice);
        if (selectedVoice) {
          utterance.voice = selectedVoice;
        }
      }

      // Event handlers
      utterance.onstart = () => {
        this.isSpeaking = true;
        this.emit('start');
      };

      utterance.onend = () => {
        this.isSpeaking = false;
        this.currentUtterance = null;
        this.emit('end');
        resolve();
      };

      utterance.onerror = (event) => {
        this.isSpeaking = false;
        this.currentUtterance = null;
        this.emit('error', event);
        reject(event);
      };

      this.currentUtterance = utterance;
      this.synthesis.speak(utterance);
    });
  }

  /**
   * Stop current speech
   */
  stop() {
    if (this.isSpeaking) {
      this.synthesis.cancel();
      this.isSpeaking = false;
      this.currentUtterance  = null;
    }
  }

  /**
   * Pause current speech
   */
  pause() {
    if (this.isSpeaking && !this.synthesis.paused) {
      this.synthesis.pause();
    }
  }

  /**
   * Resume paused speech
   */
  resume() {
    if (this.isSpeaking && this.synthesis.paused) {
      this.synthesis.resume();
    }
  }

  /**
   * Start listening for speech input
   * @param {object} options - Recognition options (language, continuous)
   * @returns {Promise} Resolves with transcript
   */
  listen(options = {}) {
    return new Promise((resolve, reject) => {
      if (!this.isRecognitionSupported()) {
        reject(new Error('Speech recognition not supported'));
        return;
      }

      if (this.isListening) {
        reject(new Error('Already listening'));
        return;
      }

      this.recognition.lang = options.language || 'en-US';
      this.recognition.continuous = options.continuous || false;

      let finalTranscript = '';
      let interimTranscript = '';

      this.recognition.onstart = () => {
        this.isListening = true;
        this.emit('listening-start');
      };

      this.recognition.onresult = (event) => {
        interimTranscript = '';
        
        for (let i = event.resultIndex; i < event.results.length; i++) {
          const transcript = event.results[i][0].transcript;
          
          if (event.results[i].isFinal) {
            finalTranscript += transcript + ' ';
          } else {
            interimTranscript += transcript;
          }
        }

        this.emit('transcript', {
          final: finalTranscript.trim(),
          interim: interimTranscript.trim(),
          isFinal: false
        });
      };

      this.recognition.onend = () => {
        this.isListening = false;
        this.emit('listening-end');
        resolve(finalTranscript.trim());
      };

      this.recognition.onerror = (event) => {
        this.isListening = false;
        this.emit('listening-error', event);
        reject(event);
      };

      this.recognition.start();
    });
  }

  /**
   * Stop listening
   */
  stopListening() {
    if (this.isListening && this.recognition) {
      this.recognition.stop();
      this.isListening = false;
    }
  }

  /**
   * Event emitter
   */
  on(event, callback) {
    if (!this.listeners[event]) {
      this.listeners[event] = [];
    }
    this.listeners[event].push(callback);
  }

  off(event, callback) {
    if (!this.listeners[event]) return;
    this.listeners[event] = this.listeners[event].filter(cb => cb !== callback);
  }

  emit(event, data) {
    if (!this.listeners[event]) return;
    this.listeners[event].forEach(callback => callback(data));
  }
}

// Create singleton instance
const voiceManager = new VoiceManager();

export default voiceManager;

// Helper functions for easier usage
export const speak = (text, options) => voiceManager.speak(text, options);
export const stopSpeaking = () => voiceManager.stop();
export const listen = (options) => voiceManager.listen(options);
export const stopListening = () => voiceManager.stopListening();
export const isSynthesisSupported = () => voiceManager.isSynthesisSupported();
export const isRecognitionSupported = () => voiceManager.isRecognitionSupported();
