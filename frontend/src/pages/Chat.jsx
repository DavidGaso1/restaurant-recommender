import React, { useRef, useEffect, useState } from 'react';
import { Send, Bot, User, Loader2, Sparkles, Camera, Image as ImageIcon, X } from 'lucide-react';
import axios from 'axios';
import { useAuthStore, useChatStore } from '@/store';
import CameraCapture from '@/components/CameraCapture';

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

const Chat = () => {
  const { user } = useAuthStore();
  const { messages, isLoading, sendMessage, analyzeImage, addMessage } = useChatStore();
  const [inputText, setInputText] = useState('');
  const [showCamera, setShowCamera] = useState(false);
  const [foods, setFoods] = useState([]);
  const messagesEndRef = useRef(null);
  const fileInputRef = useRef(null);

  // Initial greeting if empty
  useEffect(() => {
    if (messages.length === 0) { 
      addMessage({
        id: 'init',
        role: 'assistant',
        sender: 'ai',
        text: `Hello ${user?.name || 'there'}! I'm your personal AI Health Advisor. I can help you with nutrition advice, meal planning, and finding healthy restaurants. You can also upload a food image for analysis!`,
        content: `Hello ${user?.name || 'there'}! I'm your personal AI Health Advisor. I can help you with nutrition advice, meal planning, and finding healthy restaurants. You can also upload a food image for analysis!`,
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
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  const handleSendMessage = async (e) => {
    e.preventDefault();
    if (!inputText.trim() || isLoading) return;
    
    const text = inputText;
    setInputText('');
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

  const quickQuestions = [
    'What are healthy breakfast options?',
    'How can I increase my protein intake?',
    'What foods are good for heart health?',
    'Can you suggest a balanced meal plan?'
  ];

  const handleQuickQuestion = (question) => {
    setInputText(question);
    setTimeout(() => {
      sendMessage(question, user);
      setInputText('');
    }, 100);
  };

  return (
    <div className="min-h-screen bg-secondary-50 pt-4 pb-20">
      {showCamera && (
        <CameraCapture 
          onCapture={handleCameraCapture} 
          onClose={() => setShowCamera(false)} 
        />
      )}
      <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 h-[calc(100vh-8rem)] flex flex-col">
        <div className="bg-white rounded-2xl shadow-sm border border-secondary-100 flex-1 flex flex-col overflow-hidden">
          {/* Header */}
          <div className="p-4 border-b border-secondary-100 bg-primary-50 flex items-center space-x-3">
            <div className="w-10 h-10 bg-primary-600 rounded-full flex items-center justify-center text-white">
              <Bot size={24} />
            </div>
            <div>
              <h1 className="font-bold text-secondary-900">Ndu</h1>
              <p className="text-xs text-secondary-600 flex items-center">
                <span className="w-2 h-2 bg-green-500 rounded-full mr-1"></span>
                Online • Powered by Shield Tech
              </p>
            </div>
          </div>

          {/* Messages Area */}
          <div className="flex-1 overflow-y-auto p-4 space-y-4 bg-secondary-50/50">
            {messages.map((msg, idx) => (
              <div
                key={msg.id || idx}
                className={`flex flex-col ${msg.role === 'user' ? 'items-end' : 'items-start'}`}
              >
                <div className={`flex max-w-[80%] ${msg.role === 'user' ? 'flex-row-reverse' : 'flex-row'} items-end space-x-2`}>
                  <div className={`w-8 h-8 rounded-full flex items-center justify-center flex-shrink-0 ${
                    msg.role === 'user' ? 'bg-secondary-200 ml-2' : 'bg-primary-100 mr-2'
                  }`}>
                    {msg.role === 'user' ? <User size={16} className="text-secondary-600" /> : <Bot size={16} className="text-primary-600" />}
                  </div>
                  
                  <div className={`p-4 rounded-2xl shadow-sm ${
                    msg.role === 'user' 
                      ? 'bg-primary-600 text-white rounded-br-none' 
                      : msg.isError 
                        ? 'bg-red-50 text-red-900 border border-red-200 rounded-bl-none'
                        : 'bg-white text-secondary-800 border border-secondary-100 rounded-bl-none'
                  }`}>
                    {msg.role === 'assistant' && !msg.isError && (
                      <div className="flex items-center space-x-2 mb-2 border-b border-black/5 pb-2">
                        <span className="text-xs font-bold uppercase tracking-wider opacity-70">Ndu</span>
                        {msg.ragUsed && (
                          <span className="text-[10px] bg-primary-100 text-primary-700 px-1.5 py-0.5 rounded-full flex items-center">
                            <Sparkles size={6} className="mr-1" /> RAG
                          </span>
                        )}
                        {msg.isAnalysis && (
                          <span className="text-[10px] bg-purple-100 text-purple-700 px-1.5 py-0.5 rounded-full flex items-center">
                            <Camera size={6} className="mr-1" /> Vision
                          </span>
                        )}
                      </div>
                    )}
                    
                    {msg.isImage && msg.imageUrl && (
                      <div className="mb-2 rounded-lg overflow-hidden border border-white/20">
                        <img src={msg.imageUrl} alt="Uploaded food" className="max-w-full h-auto max-h-48 object-cover" />
                      </div>
                    )}

                    <p className="text-sm leading-relaxed whitespace-pre-wrap">{msg.content || msg.text}</p>
                    
                    <span className={`text-[10px] mt-1 block ${
                      msg.role === 'user' ? 'text-primary-100' : 'text-secondary-400'
                    }`}>
                      {new Date(msg.timestamp).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
                    </span>
                  </div>
                </div>

                {/* Rich Food Preview Cards */}
                {msg.role === 'assistant' && foods.length > 0 && (msg.content || msg.text) && (
                  <div className="w-full max-w-[80%] ml-12 mt-2 space-y-2">
                    {foods.filter(food => 
                      (msg.content || msg.text).toLowerCase().includes(food.name.toLowerCase()) || 
                      (msg.content || msg.text).includes(food.diet_link)
                    ).map(food => (
                      <div key={food.id} className="bg-white rounded-xl border border-secondary-200 shadow-md overflow-hidden animate-slide-up hover:shadow-lg transition-shadow">
                        <div className="flex flex-col sm:flex-row">
                          <div className="relative h-32 sm:h-auto sm:w-48">
                            <img src={food.image_url} alt={food.name} className="w-full h-full object-cover" />
                          </div>
                          <div className="p-3 flex-1 flex flex-col justify-between">
                            <div>
                              <h4 className="font-bold text-secondary-900">{food.name}</h4>
                              <p className="text-xs text-secondary-600 mt-1 line-clamp-2">{food.short_description}</p>
                            </div>
                            <a 
                              href={food.diet_link} 
                              target="_blank" 
                              rel="noopener noreferrer"
                              className="mt-2 text-center bg-primary-50 text-primary-700 hover:bg-primary-100 py-1.5 rounded-lg text-xs font-medium transition-colors"
                            >
                              View Diet Details
                            </a>
                          </div>
                        </div>
                      </div>
                    ))}
                  </div>
                )}
              </div>
            ))}
            {isLoading && (
              <div className="flex justify-start">
                <div className="flex items-end space-x-2">
                  <div className="w-8 h-8 bg-primary-100 rounded-full flex items-center justify-center flex-shrink-0 mr-2">
                    <Bot size={16} className="text-primary-600" />
                  </div>
                  <div className="bg-white p-4 rounded-2xl rounded-bl-none border border-secondary-100 shadow-sm">
                    <div className="flex items-center space-x-2">
                      <Loader2 className="animate-spin text-primary-600" size={20} />
                      <span className="text-sm text-secondary-500">Analyzing...</span>
                    </div>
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

          {/* Input Area */}
          <div className="p-4 bg-white border-t border-secondary-100">
            <form onSubmit={handleSendMessage} className="flex space-x-2">
              <button
                type="button"
                onClick={() => setShowCamera(true)}
                className="p-3 rounded-xl border border-secondary-200 text-secondary-500 hover:bg-secondary-50 transition-colors"
                title="Take photo"
                disabled={isLoading}
              >
                <Camera size={20} />
              </button>
              <button
                type="button"
                onClick={() => fileInputRef.current?.click()}
                className="p-3 rounded-xl border border-secondary-200 text-secondary-500 hover:bg-secondary-50 transition-colors"
                title="Upload food image"
                disabled={isLoading}
              >
                <ImageIcon size={20} />
              </button>
              <input 
                type="file" 
                ref={fileInputRef} 
                className="hidden" 
                accept="image/*"
                onChange={handleImageUpload}
              />
              
              <input
                type="text"
                value={inputText}
                onChange={(e) => setInputText(e.target.value)}
                placeholder="Ask about food, nutrition, or upload an image..."
                className="flex-1 px-4 py-3 rounded-xl border border-secondary-200 focus:ring-2 focus:ring-primary-500 focus:border-transparent outline-none transition-all bg-secondary-50"
                disabled={isLoading}
              />
              <button
                type="submit"
                disabled={!inputText.trim() || isLoading}
                className="bg-primary-600 text-white p-3 rounded-xl hover:bg-primary-700 transition-colors disabled:opacity-50 disabled:cursor-not-allowed shadow-sm"
              >
                {isLoading ? <Loader2 className="animate-spin" size={20} /> : <Send size={20} />}
              </button>
            </form>
          </div>
        </div>
      </div>
    </div>
  );
};

export default Chat;
