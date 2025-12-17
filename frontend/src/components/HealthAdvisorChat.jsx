import { useState, useEffect, useRef } from 'react';
import { Send, Bot, Loader2, Sparkles, X, Minimize2, Image as ImageIcon, Camera } from 'lucide-react';
import axios from 'axios';
import { useAuthStore, useChatStore } from '@/store';
import CameraCapture from '@/components/CameraCapture';

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

const HealthAdvisorChat = ({ isMinimized, onToggleMinimize, onClose }) => {
  const { user } = useAuthStore();
  const { messages, isLoading, sendMessage, analyzeImage, addMessage } = useChatStore();
  const [input, setInput] = useState('');
  const [foods, setFoods] = useState([]);
  const [showCamera, setShowCamera] = useState(false);
  const messagesEndRef = useRef(null);
  const inputRef = useRef(null);
  const fileInputRef = useRef(null);

  // Initial greeting if empty
  useEffect(() => {
    if (messages.length === 0) {
      addMessage({
        id: 'init-floating',
        role: 'assistant',
        sender: 'ai',
        text: `Hi ${user?.name || 'there'}! 👋 I'm your AI Health Advisor. I'm here to help you with nutrition advice, meal planning, and dietary questions. You can also upload food images!`,
        content: `Hi ${user?.name || 'there'}! 👋 I'm your AI Health Advisor. I'm here to help you with nutrition advice, meal planning, and dietary questions. You can also upload food images!`,
        timestamp: new Date().toISOString()
      });
    }
  }, [messages.length, user?.name, addMessage]);

  // Fetch food items for recommendations
  useEffect(() => {
    const fetchFoods = async () => {
      try {
        const resp = await axios.get(`${API_URL}/api/foods`);
        if (resp.data && resp.data.foods) {
          setFoods(resp.data.foods);
        }
      } catch (err) {
        console.error('Failed to fetch foods:', err);
      }
    };
    fetchFoods();
  }, []);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  useEffect(() => {
    if (!isMinimized) {
      inputRef.current?.focus();
    }
  }, [isMinimized]);

  const handleSend = async () => {
    if (!input.trim() || isLoading) return;
    const text = input.trim();
    setInput('');
    await sendMessage(text, user);
  };

  const handleImageUpload = (e) => {
    const file = e.target.files?.[0];
    if (file) {
      analyzeImage(file);
    }
    // Reset input
    if (fileInputRef.current) fileInputRef.current.value = '';
  };

  const handleCameraCapture = (file) => {
    analyzeImage(file);
    setShowCamera(false);
  };

  const handleKeyPress = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  const quickQuestions = [
    'What are healthy breakfast options?',
    'How can I increase my protein intake?',
    'What foods are good for heart health?',
    'Can you suggest a balanced meal plan?'
  ];

  const handleQuickQuestion = (question) => {
    setInput(question);
    setTimeout(() => {
      // We need to manually trigger send since state update might not be immediate enough for handleSend to pick up 'input'
      // Better to call sendMessage directly
      sendMessage(question, user);
    }, 100);
  };

  if (isMinimized) {
    return (
      <div className="fixed bottom-6 right-6 z-50">
        <button
          onClick={onToggleMinimize}
          className="relative bg-gradient-to-br from-primary-600 to-primary-700 text-white rounded-full p-4 shadow-2xl hover:shadow-primary-500/50 transition-all duration-300 hover:scale-110 group"
        >
          <Bot size={28} className="group-hover:rotate-12 transition-transform" />
          <span className="absolute -top-1 -right-1 w-3 h-3 bg-green-500 rounded-full border-2 border-white animate-pulse" />
        </button>
      </div>
    );
  }

  return (
    <>
      {showCamera && (
        <CameraCapture 
          onCapture={handleCameraCapture} 
          onClose={() => setShowCamera(false)} 
        />
      )}
      <div className="fixed bottom-6 right-6 w-full max-w-md h-[600px] bg-white rounded-2xl shadow-2xl border border-secondary-100 flex flex-col z-50 animate-slide-up">
        {/* Header */}
        <div className="bg-gradient-to-r from-primary-600 to-primary-700 text-white p-4 rounded-t-2xl flex items-center justify-between">
          <div className="flex items-center space-x-3">
            <div className="relative">
              <div className="w-10 h-10 bg-white/20 backdrop-blur-sm rounded-full flex items-center justify-center">
                <Bot size={24} />
              </div>
              <span className="absolute bottom-0 right-0 w-3 h-3 bg-green-400 rounded-full border-2 border-white" />
            </div>
            <div>
              <h3 className="font-bold text-lg">AI Health Advisor</h3>
              <p className="text-xs text-primary-100 flex items-center">
                <Sparkles size={12} className="mr-1" /> Powered by RAG & Vision
              </p>
            </div>
          </div>
          <div className="flex items-center space-x-2">
            <button onClick={onToggleMinimize} className="p-2 hover:bg-white/10 rounded-lg transition-colors" title="Minimize">
              <Minimize2 size={18} />
            </button>
            <button onClick={onClose} className="p-2 hover:bg-white/10 rounded-lg transition-colors" title="Close">
              <X size={18} />
            </button>
          </div>
        </div>

        {/* Messages */}
        <div className="flex-1 overflow-y-auto p-4 space-y-4 bg-secondary-50">
          {messages.map((msg, idx) => (
            <div key={msg.id || idx} className={`flex flex-col ${msg.role === 'user' ? 'items-end' : 'items-start'}`}>
              <div className={`max-w-[85%] rounded-2xl p-3 mb-1 ${msg.role === 'user' ? 'bg-primary-600 text-white' : msg.isError ? 'bg-red-50 text-red-900 border border-red-200' : 'bg-white text-secondary-900 border border-secondary-100 shadow-sm'}`}>
                {msg.role === 'assistant' && (
                  <div className="flex items-center space-x-2 mb-2">
                    <Bot size={16} className="text-primary-600" />
                    <span className="text-xs font-semibold text-secondary-500">AI Advisor</span>
                    {msg.ragUsed && (
                      <span className="text-xs bg-primary-100 text-primary-700 px-2 py-0.5 rounded-full flex items-center">
                        <Sparkles size={10} className="mr-1" /> RAG
                      </span>
                    )}
                    {msg.isAnalysis && (
                      <span className="text-xs bg-purple-100 text-purple-700 px-2 py-0.5 rounded-full flex items-center">
                        <Camera size={10} className="mr-1" /> Vision
                      </span>
                    )}
                  </div>
                )}
                
                {msg.isImage && msg.imageUrl && (
                  <div className="mb-2 rounded-lg overflow-hidden border border-white/20">
                    <img src={msg.imageUrl} alt="Uploaded food" className="max-w-full h-auto max-h-32 object-cover" />
                  </div>
                )}

                <p className="text-sm whitespace-pre-wrap leading-relaxed">{msg.content || msg.text}</p>
                
                <div className={`text-xs mt-2 ${msg.role === 'user' ? 'text-primary-100' : 'text-secondary-400'}`}>
                  {new Date(msg.timestamp).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
                </div>
              </div>

              {/* Rich Food Preview Cards */}
              {msg.role === 'assistant' && foods.length > 0 && (msg.content || msg.text) && (
                <div className="w-full max-w-[85%] space-y-2 mb-4">
                  {foods.filter(food => 
                    (msg.content || msg.text).toLowerCase().includes(food.name.toLowerCase()) || 
                    (msg.content || msg.text).includes(food.diet_link)
                  ).map(food => (
                    <div key={food.id} className="bg-white rounded-xl border border-secondary-200 shadow-md overflow-hidden animate-slide-up hover:shadow-lg transition-shadow">
                      <div className="relative h-32 w-full">
                        <img src={food.image_url} alt={food.name} className="w-full h-full object-cover" />
                        <div className="absolute inset-0 bg-gradient-to-t from-black/60 to-transparent flex items-end p-3">
                          <h4 className="text-white font-bold text-base shadow-sm">{food.name}</h4>
                        </div>
                      </div>
                      <div className="p-3">
                        <p className="text-xs text-secondary-600 mb-3 line-clamp-2">{food.short_description}</p>
                        <a 
                          href={food.diet_link} 
                          target="_blank" 
                          rel="noopener noreferrer"
                          className="block w-full text-center bg-primary-50 text-primary-700 hover:bg-primary-100 py-2 rounded-lg text-sm font-medium transition-colors"
                        >
                          View Diet Details
                        </a>
                      </div>
                    </div>
                  ))}
                </div>
              )}
            </div>
          ))}
          {isLoading && (
            <div className="flex justify-start">
              <div className="bg-white text-secondary-900 border border-secondary-100 rounded-2xl p-3 shadow-sm">
                <div className="flex items-center space-x-2">
                  <Loader2 className="animate-spin text-primary-600" size={16} />
                  <span className="text-sm text-secondary-500">AI is thinking...</span>
                </div>
              </div>
            </div>
          )}
          <div ref={messagesEndRef} />
        </div>

        {/* Quick Questions */}
        {messages.length === 1 && !isLoading && (
          <div className="px-4 py-3 bg-white border-t border-secondary-100">
            <p className="text-xs font-semibold text-secondary-500 mb-2">Quick Questions:</p>
            <div className="flex flex-wrap gap-2">
              {quickQuestions.map((q, i) => (
                <button key={i} onClick={() => handleQuickQuestion(q)} className="text-xs bg-primary-50 text-primary-700 px-3 py-1.5 rounded-full hover:bg-primary-100 transition-colors border border-primary-200">
                  {q}
                </button>
              ))}
            </div>
          </div>
        )}

        {/* Input */}
        <div className="p-4 bg-white border-t border-secondary-100 rounded-b-2xl">
          <div className="flex items-end space-x-2">
            <button
              onClick={() => setShowCamera(true)}
              className="p-3 rounded-xl border border-secondary-200 text-secondary-500 hover:bg-secondary-50 transition-colors"
              title="Take photo"
              disabled={isLoading}
            >
              <Camera size={20} />
            </button>
            <button
              onClick={() => fileInputRef.current?.click()}
              className="p-3 rounded-xl border border-secondary-200 text-secondary-500 hover:bg-secondary-50 transition-colors"
              title="Upload food image"
              disabled={isLoading}
            >
              <ImageIcon size={20} />
            </button>
            <input
              ref={inputRef}
              type="text"
              value={input}
              onChange={(e) => setInput(e.target.value)}
              onKeyDown={handleKeyPress}
              placeholder="Ask a health question..."
              className="flex-1 px-4 py-3 rounded-xl border border-secondary-200 focus:ring-2 focus:ring-primary-500 focus:border-transparent outline-none transition-all bg-secondary-50"
              disabled={isLoading}
            />
            <button
              onClick={handleSend}
              disabled={!input.trim() || isLoading}
              className="bg-primary-600 text-white p-3 rounded-xl hover:bg-primary-700 transition-colors disabled:opacity-50 disabled:cursor-not-allowed shadow-sm"
            >
              {isLoading ? <Loader2 className="animate-spin" size={20} /> : <Send size={20} />}
            </button>
          </div>
          <input 
            type="file" 
            ref={fileInputRef} 
            className="hidden" 
            accept="image/*"
            onChange={handleImageUpload}
          />
        </div>
      </div>
    </>
  );
};

export default HealthAdvisorChat;
