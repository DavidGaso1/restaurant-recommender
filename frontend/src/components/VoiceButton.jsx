import React from 'react';
import { Mic, MicOff, X, Loader2, Volume2 } from 'lucide-react';
import { useVoiceStore } from '@/stores/voice';
import { AnimatePresence, motion } from 'framer-motion';

const VoiceButton = ({ className = '' }) => {
  const { isListening, isSpeaking, setInterfaceOpen } = useVoiceStore();

  const handleClick = () => {
    setInterfaceOpen(true);
  };

  return (
    <motion.button
      whileHover={{ scale: 1.05 }}
      whileTap={{ scale: 0.95 }}
      onClick={handleClick}
      className={`
        fixed bottom-6 right-6 z-50 
        w-14 h-14 rounded-full shadow-lg 
        flex items-center justify-center 
        transition-colors duration-300
        ${isListening 
          ? 'bg-red-500 text-white shadow-red-500/30' 
          : isSpeaking
            ? 'bg-blue-500 text-white shadow-blue-500/30'
            : 'bg-primary-600 text-white shadow-primary-600/30 hover:bg-primary-700'
        }
        ${className}
      `}
      aria-label={isListening ? "Stop listening" : "Start voice command"}
    >
      <AnimatePresence mode="wait">
        {isListening ? (
          <motion.div
            key="listening"
            initial={{ scale: 0 }}
            animate={{ scale: 1 }}
            exit={{ scale: 0 }}
          >
            <div className="relative">
              <span className="absolute -inset-1 rounded-full bg-white/30 animate-ping" />
              <Mic size={24} />
            </div>
          </motion.div>
        ) : isSpeaking ? (
          <motion.div
            key="speaking"
            initial={{ scale: 0 }}
            animate={{ scale: 1 }}
            exit={{ scale: 0 }}
          >
            <Volume2 size={24} className="animate-pulse" />
          </motion.div>
        ) : (
          <motion.div
            key="idle"
            initial={{ scale: 0 }}
            animate={{ scale: 1 }}
            exit={{ scale: 0 }}
          >
            <Mic size={24} />
          </motion.div>
        )}
      </AnimatePresence>
    </motion.button>
  );
};

export default VoiceButton;
