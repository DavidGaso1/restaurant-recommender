/**
 * Wake Word Detector
 * Listens for "Hey NutriDine" or "Hey Ndu" to activate voice interface
 */

import voiceManager from './voice';

class WakeWordDetector {
  constructor() {
    this.isListening = false;
    this.recognition = null;
    this.onWakeWordDetected = null;
    this.wakeWords = ['hey nutridine', 'hey ndu', 'nutridine', 'okay nutridine'];
  }

  /**
   * Check if wake word is in the transcript
   */
  containsWakeWord(text) {
    const normalized = text.toLowerCase().trim();
    return this.wakeWords.some(word => normalized.includes(word));
  }

  /**
   * Start listening for wake word
   */
  start(callback) {
    if (this.isListening) {
      console.log('Wake word detector already running');
      return;
    }

    this.onWakeWordDetected = callback;

    // Check if speech recognition is supported
    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
    if (!SpeechRecognition) {
      console.warn('Speech recognition not supported in this browser');
      return;
    }

    // Create recognition instance
    this.recognition = new SpeechRecognition();
    this.recognition.continuous = true; // Keep listening
    this.recognition.interimResults = true; // Get partial results
    this.recognition.lang = 'en-US';

    // Handle results
    this.recognition.onresult = (event) => {
      for (let i = event.resultIndex; i < event.results.length; i++) {
        const transcript = event.results[i][0].transcript;
        
        if (this.containsWakeWord(transcript)) {
          console.log('Wake word detected:', transcript);
          
          // Trigger callback
          if (this.onWakeWordDetected) {
            this.onWakeWordDetected();
          }
          
          // Stop temporarily to avoid repeated triggers
          this.pause();
          
          // Resume after 3 seconds
          setTimeout(() => {
            if (!this.isListening) return; // Don't resume if manually stopped
            this.resume();
          }, 3000);
        }
      }
    };

    // Handle errors
    this.recognition.onerror = (event) => {
      console.error('Wake word detection error:', event.error);
      
      // Restart if it was an aborted or network error
      if (event.error === 'aborted' || event.error === 'network') {
        setTimeout(() => {
          if (this.isListening) {
            this.recognition.start();
          }
        }, 1000);
      }
    };

    // Handle end
    this.recognition.onend = () => {
      // Restart if we're still supposed to be listening
      if (this.isListening) {
        this.recognition.start();
      }
    };

    // Start recognition
    try {
      this.recognition.start();
      this.isListening = true;
      console.log('Wake word detector started');
    } catch (error) {
      console.error('Failed to start wake word detector:', error);
    }
  }

  /**
   * Pause wake word detection temporarily
   */
  pause() {
    if (this.recognition && this.isListening) {
      this.recognition.stop();
      this.isListening = false;
    }
  }

  /**
   * Resume wake word detection
   */
  resume() {
    if (this.recognition && !this.isListening) {
      try {
        this.recognition.start();
        this.isListening = true;
      } catch (error) {
        console.error('Failed to resume wake word detector:', error);
      }
    }
  }

  /**
   * Stop wake word detection completely
   */
  stop() {
    if (this.recognition) {
      this.recognition.stop();
      this.recognition = null;
    }
    this.isListening = false;
    this.onWakeWordDetected = null;
  }
}

// Create singleton instance
const wakeWordDetector = new WakeWordDetector();

export default wakeWordDetector;
