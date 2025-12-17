// DEPRECATED: This component is replaced by NutriVoicePage.jsx
import React, { useEffect, useRef } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { X, Mic, Send, Settings, Volume2, VolumeX, Globe, ShoppingCart, Info } from 'lucide-react';
import { useVoiceStore } from '@/stores/voice';

const VoiceInterface = () => {
  const { 
    isListening, 
    isSpeaking, 
    transcript, 
    conversationHistory, 
    startListening, 
    stopListening,
    stopSpeaking,
    currentLanguage,
    setLanguage,
    isInterfaceOpen,
    setInterfaceOpen,
    actionInProgress,
    lastActionResult,
    currentIntent
  } = useVoiceStore();

  const messagesEndRef = useRef(null);

  // Scroll to bottom of transcript
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [conversationHistory, transcript.interim]);

  // Handle close
  const handleClose = () => {
    stopListening();
    stopSpeaking();
    setInterfaceOpen(false);
  };

  const toggleListening = () => {
    if (isListening) {
      stopListening();
    } else {
      startListening();
    }
  };

  if (!isInterfaceOpen) return null;

  return (
    <AnimatePresence>
      <motion.div
        initial={{ opacity: 0 }}
        animate={{ opacity: 1 }}
        exit={{ opacity: 0 }}
        className="fixed inset-0 z-40 bg-black/50 backdrop-blur-sm flex items-end justify-center sm:items-center p-4"
        onClick={handleClose}
      >
        <motion.div
          initial={{ y: '100%' }}
          animate={{ y: 0 }}
          exit={{ y: '100%' }}
          transition={{ type: 'spring', damping: 25, stiffness: 300 }}
          className="bg-white w-full max-w-lg rounded-t-2xl sm:rounded-2xl shadow-2xl overflow-hidden max-h-[80vh] flex flex-col"
          onClick={(e) => e.stopPropagation()}
        >
          {/* Header */}
          <div className="p-4 border-b border-gray-100 flex items-center justify-between bg-white sticky top-0 z-10">
            <div className="flex items-center gap-2">
              <div className={`w-2 h-2 rounded-full ${isListening ? 'bg-red-500 animate-pulse' : 'bg-gray-300'}`} />
              <h3 className="font-bold text-gray-800">Voice Assistant</h3>
            </div>
            <div className="flex items-center gap-2">
              <button className="p-2 hover:bg-gray-100 rounded-full text-gray-500 transition-colors">
                <Settings size={20} />
              </button>
              <button 
                onClick={handleClose}
                className="p-2 hover:bg-gray-100 rounded-full text-gray-500 transition-colors"
              >
                <X size={20} />
              </button>
            </div>
          </div>

          {/* Transcript Area */}
          <div className="flex-1 overflow-y-auto p-4 space-y-4 min-h-[300px] bg-gray-50">
            {/* Welcome Message */}
            {conversationHistory.length === 0 && (
              <div className="text-center text-gray-400 py-8">
                <Mic size={48} className="mx-auto mb-4 opacity-20" />
                <p>Tap the microphone to start speaking</p>
                <p className="text-sm mt-2">Try saying "Find healthy restaurants" or "What should I eat?"</p>
              </div>
            )}

            {/* History */}
            {conversationHistory.map((msg, idx) => (
              <div 
                key={idx} 
                className={`flex ${msg.sender === 'user' ? 'justify-end' : 'justify-start'}`}
              >
                <div 
                  className={`
                    max-w-[80%] p-3 rounded-2xl text-sm
                    ${msg.sender === 'user' 
                      ? 'bg-primary-600 text-white rounded-tr-none' 
                      : 'bg-white border border-gray-200 text-gray-800 rounded-tl-none shadow-sm'
                    }
                  `}
                >
                  {msg.text}
                </div>
              </div>
            ))}

            {/* Live Transcript */}
            {(transcript.interim || (isListening && !transcript.final)) && (
              <div className="flex justify-end">
                <div className="max-w-[80%] p-3 rounded-2xl rounded-tr-none bg-primary-50 border border-primary-100 text-primary-800 text-sm italic">
                  {transcript.interim || 'Listening...'}
                  <span className="inline-block w-1 h-3 ml-1 bg-primary-400 animate-pulse"/>
                </div>
              </div>
            )}
            
            {/* Action Results */}
            {lastActionResult && lastActionResult.data && (
              <div className="bg-white border border-gray-200 rounded-lg p-4 shadow-sm">
                {/* Show Options Action */}
                {lastActionResult.data.action === 'show_options' && lastActionResult.data.items && (
                  <div className="space-y-3">
                    <p className="text-sm text-gray-600 font-medium">Found {lastActionResult.data.items.length} options:</p>
                    {lastActionResult.data.items.slice(0, 3).map((item, idx) => (
                      <div key={idx} className="flex items-center gap-3 p-3 bg-gray-50 rounded-lg hover:bg-gray-100 cursor-pointer transition-colors">
                        <div className="w-16 h-16 bg-gradient-to-br from-orange-400 to-orange-600 rounded-lg flex items-center justify-center text-white font-bold text-xl">
                          {item.name?.[0] || '?'}
                        </div>
                        <div className="flex-1">
                          <h4 className="font-semibold text-gray-800">{item.name}</h4>
                          <p className="text-sm text-gray-500">{item.restaurant}</p>
                        </div>
                        <ShoppingCart size={20} className="text-gray-400" />
                      </div>
                    ))}
                  </div>
                )}

                {/* Show Restaurants Action */}
                {lastActionResult.data.action === 'show_restaurants' && lastActionResult.data.restaurants && (
                  <div className="space-y-2">
                    <p className="text-sm text-gray-600 font-medium mb-3">Restaurants:</p>
                    {lastActionResult.data.restaurants.slice(0, 5).map((restaurant, idx) => (
                      <div key={idx} className="p-3 bg-orange-50 rounded-lg text-gray-800">
                        <p className="font-medium">{restaurant}</p>
                      </div>
                    ))}
                  </div>
                )}

                {/* Show Health Analysis */}
                {lastActionResult.data.action === 'show_health_analysis' && lastActionResult.data.analysis && (
                  <div className="space-y-3">
                    <div className="flex items-center justify-between">
                      <h4 className="font-semibold text-gray-800">Health Analysis</h4>
                      <span className="px-3 py-1 bg-green-100 text-green-700 rounded-full text-sm font-medium">
                        Score: {lastActionResult.data.analysis.health_score}/100
                      </span>
                    </div>
                    {lastActionResult.data.analysis.health_benefits && lastActionResult.data.analysis.health_benefits.length > 0 && (
                      <div>
                        <p className="text-xs text-gray-500 uppercase tracking-wide mb-1">Benefits</p>
                        <ul className="list-disc list-inside text-sm text-gray-700 space-y-1">
                          {lastActionResult.data.analysis.health_benefits.slice(0, 2).map((benefit, idx) => (
                            <li key={idx}>{benefit}</li>
                          ))}
                        </ul>
                      </div>
                    )}
                  </div>
                )}
              </div>
            )}
            
            {/* Action In Progress Indicator */}
            {actionInProgress && (
              <div className="flex justify-center">
                <div className="bg-gray-100 px-4 py-2 rounded-full text-sm text-gray-600 flex items-center gap-2">
                  <div className="w-4 h-4 border-2 border-gray-400 border-t-transparent rounded-full animate-spin" />
                  Processing...
                </div>
              </div>
            )}
            
            <div ref={messagesEndRef} />
          </div>

          {/* Controls */}
          <div className="p-6 bg-white border-t border-gray-100">
            <div className="flex items-center justify-center gap-6">
              <button 
                onClick={() => setLanguage(currentLanguage === 'en-US' ? 'es-ES' : 'en-US')} // Simple toggle for now
                className="p-3 rounded-full text-gray-400 hover:bg-gray-100 transition-colors"
                title="Change Language"
              >
                <Globe size={24} />
              </button>

              <button
                onClick={toggleListening}
                className={`
                  w-16 h-16 rounded-full flex items-center justify-center shadow-lg transition-all transform hover:scale-105 active:scale-95
                  ${isListening 
                    ? 'bg-red-500 text-white shadow-red-500/30' 
                    : 'bg-primary-600 text-white shadow-primary-600/30'
                  }
                `}
              >
                {isListening ? (
                  <div className="w-6 h-6 rounded-sm bg-white" /> // Stop icon
                ) : (
                  <Mic size={32} />
                )}
              </button>

              <button 
                onClick={stopSpeaking}
                className={`p-3 rounded-full transition-colors ${isSpeaking ? 'text-blue-500 bg-blue-50' : 'text-gray-400 hover:bg-gray-100'}`}
                disabled={!isSpeaking}
              >
                {isSpeaking ? <Volume2 size={24} /> : <VolumeX size={24} />}
              </button>
            </div>
            
            <div className="text-center mt-4 text-xs font-medium">
              {actionInProgress ? (
                <span className="text-blue-600">Processing your request...</span>
              ) : isListening ? (
                <span className="text-red-600">Listening...</span>
              ) : (
                <span className="text-gray-400">Tap mic to speak</span>
              )}
            </div>
          </div>
        </motion.div>
      </motion.div>
    </AnimatePresence>
  );
};

export default VoiceInterface;
