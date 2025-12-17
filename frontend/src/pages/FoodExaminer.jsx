import React, { useState, useRef, useEffect } from 'react';
import { Upload, Camera, Send, MessageSquare, Image as ImageIcon, Loader, Info, AlertTriangle, CheckCircle } from 'lucide-react';
import { api } from '../api';
import { useAuthStore } from '../store';

const FoodExaminer = () => {
  const { user } = useAuthStore();
  const [activeTab, setActiveTab] = useState('scan'); // 'scan' or 'chat'
  
  // Scan State
  const [selectedImage, setSelectedImage] = useState(null);
  const [previewUrl, setPreviewUrl] = useState(null);
  const [isAnalyzing, setIsAnalyzing] = useState(false);
  const [analysisResult, setAnalysisResult] = useState(null);
  const fileInputRef = useRef(null);

  // Chat State
  const [messages, setMessages] = useState([
    { role: 'assistant', content: "Hello! I'm your AI Food Companion. Ask me anything about nutrition, diets, or health!" }
  ]);
  const [inputMessage, setInputMessage] = useState('');
  const [isChatting, setIsChatting] = useState(false);
  const chatEndRef = useRef(null);

  // Scroll to bottom of chat
  useEffect(() => {
    chatEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  const handleImageSelect = (e) => {
    const file = e.target.files[0];
    if (file) {
      setSelectedImage(file);
      setPreviewUrl(URL.createObjectURL(file));
      setAnalysisResult(null);
    }
  };

  const handleAnalyze = async () => {
    if (!selectedImage) return;

    setIsAnalyzing(true);
    try {
      const formData = new FormData();
      formData.append('file', selectedImage);
      if (user) {
        formData.append('user_profile', JSON.stringify(user));
      }

      const response = await api.health.analyzeImage(formData);
      setAnalysisResult(response);
    } catch (error) {
      console.error("Analysis failed:", error);
      alert("Failed to analyze image. Please try again.");
    } finally {
      setIsAnalyzing(false);
    }
  };

  const handleSendMessage = async (e) => {
    e.preventDefault();
    if (!inputMessage.trim()) return;

    const userMsg = { role: 'user', content: inputMessage };
    setMessages(prev => [...prev, userMsg]);
    setInputMessage('');
    setIsChatting(true);

    try {
      const response = await api.health.chat({
        question: userMsg.content,
        user_profile: user,
        session_id: 'user_' + (user?.user_id || 'guest')
      });

      const aiMsg = { 
        role: 'assistant', 
        content: response.answer,
        sources: response.source
      };
      setMessages(prev => [...prev, aiMsg]);
    } catch (error) {
      console.error("Chat failed:", error);
      setMessages(prev => [...prev, { role: 'assistant', content: "I'm having trouble connecting right now. Please try again later." }]);
    } finally {
      setIsChatting(false);
    }
  };

  return (
    <div className="container mx-auto px-4 py-8 max-w-4xl">
      <div className="text-center mb-8">
        <h1 className="text-4xl font-display font-bold text-slate-800 mb-2">Food Examiner</h1>
        <p className="text-slate-600">Your personal AI nutritionist and food analyzer</p>
      </div>

      {/* Tabs */}
      <div className="flex justify-center mb-8">
        <div className="bg-white p-1 rounded-full shadow-md inline-flex">
          <button
            onClick={() => setActiveTab('scan')}
            className={`px-6 py-2 rounded-full flex items-center gap-2 transition-all ${
              activeTab === 'scan' 
                ? 'bg-emerald-500 text-white shadow-sm' 
                : 'text-slate-600 hover:bg-slate-50'
            }`}
          >
            <Camera size={18} />
            Scan Food
          </button>
          <button
            onClick={() => setActiveTab('chat')}
            className={`px-6 py-2 rounded-full flex items-center gap-2 transition-all ${
              activeTab === 'chat' 
                ? 'bg-emerald-500 text-white shadow-sm' 
                : 'text-slate-600 hover:bg-slate-50'
            }`}
          >
            <MessageSquare size={18} />
            Diet Chat
          </button>
        </div>
      </div>

      <div className="bg-white rounded-2xl shadow-xl overflow-hidden min-h-[500px]">
        {activeTab === 'scan' ? (
          <div className="p-6 md:p-8">
            {!previewUrl ? (
              <div 
                className="border-2 border-dashed border-slate-300 rounded-xl p-12 text-center hover:bg-slate-50 transition-colors cursor-pointer"
                onClick={() => fileInputRef.current?.click()}
              >
                <div className="w-16 h-16 bg-emerald-100 text-emerald-600 rounded-full flex items-center justify-center mx-auto mb-4">
                  <Upload size={32} />
                </div>
                <h3 className="text-xl font-semibold text-slate-800 mb-2">Upload Food Photo</h3>
                <p className="text-slate-500 mb-6">Take a picture or upload an image to analyze its health benefits</p>
                <button className="btn-primary">Select Image</button>
                <input 
                  type="file" 
                  ref={fileInputRef} 
                  onChange={handleImageSelect} 
                  accept="image/*" 
                  className="hidden" 
                />
              </div>
            ) : (
              <div className="grid md:grid-cols-2 gap-8">
                <div className="space-y-4">
                  <div className="relative rounded-xl overflow-hidden shadow-md aspect-video bg-slate-100">
                    <img src={previewUrl} alt="Food Preview" className="w-full h-full object-cover" />
                    <button 
                      onClick={() => {
                        setPreviewUrl(null);
                        setSelectedImage(null);
                        setAnalysisResult(null);
                      }}
                      className="absolute top-2 right-2 bg-white/90 p-2 rounded-full text-slate-600 hover:text-red-500 transition-colors"
                    >
                      <Upload size={16} className="rotate-45" />
                    </button>
                  </div>
                  
                  {!analysisResult && (
                    <button 
                      onClick={handleAnalyze}
                      disabled={isAnalyzing}
                      className="w-full btn-primary py-3 flex items-center justify-center gap-2"
                    >
                      {isAnalyzing ? <Loader className="animate-spin" /> : <ImageIcon />}
                      {isAnalyzing ? 'Analyzing...' : 'Analyze Food'}
                    </button>
                  )}
                </div>

                <div className="space-y-6">
                  {isAnalyzing && (
                    <div className="h-full flex flex-col items-center justify-center text-slate-500 space-y-4">
                      <Loader size={48} className="animate-spin text-emerald-500" />
                      <p>Analyzing food contents and calculating health score...</p>
                    </div>
                  )}

                  {analysisResult && (
                    <div className="animate-fade-in space-y-6">
                      <div className="flex items-center justify-between">
                        <div>
                          <h2 className="text-2xl font-bold text-slate-800">{analysisResult.food_name || "Detected Food"}</h2>
                          <p className="text-slate-500 text-sm">AI Analysis</p>
                        </div>
                        <div className={`w-16 h-16 rounded-full flex items-center justify-center text-xl font-bold border-4 ${
                          (analysisResult.health_score || 0) >= 80 ? 'border-emerald-500 text-emerald-600 bg-emerald-50' :
                          (analysisResult.health_score || 0) >= 50 ? 'border-amber-500 text-amber-600 bg-amber-50' :
                          'border-red-500 text-red-600 bg-red-50'
                        }`}>
                          {analysisResult.health_score || '?'}
                        </div>
                      </div>

                      {/* Macros */}
                      <div className="grid grid-cols-3 gap-2">
                        <div className="bg-slate-50 p-3 rounded-lg text-center">
                          <div className="text-xs text-slate-500 uppercase font-semibold">Protein</div>
                          <div className="font-bold text-slate-800">{analysisResult.macros?.protein || '?'}g</div>
                        </div>
                        <div className="bg-slate-50 p-3 rounded-lg text-center">
                          <div className="text-xs text-slate-500 uppercase font-semibold">Carbs</div>
                          <div className="font-bold text-slate-800">{analysisResult.macros?.carbs || '?'}g</div>
                        </div>
                        <div className="bg-slate-50 p-3 rounded-lg text-center">
                          <div className="text-xs text-slate-500 uppercase font-semibold">Fat</div>
                          <div className="font-bold text-slate-800">{analysisResult.macros?.fat || '?'}g</div>
                        </div>
                      </div>

                      {/* Benefits & Concerns */}
                      <div className="space-y-4">
                        <div>
                          <h4 className="font-semibold text-emerald-700 flex items-center gap-2 mb-2">
                            <CheckCircle size={16} /> Benefits
                          </h4>
                          <ul className="text-sm text-slate-600 space-y-1 pl-6 list-disc">
                            {analysisResult.benefits?.map((benefit, i) => (
                              <li key={i}>{benefit}</li>
                            )) || <li>No specific benefits detected.</li>}
                          </ul>
                        </div>
                        
                        {analysisResult.concerns && analysisResult.concerns.length > 0 && (
                          <div>
                            <h4 className="font-semibold text-amber-700 flex items-center gap-2 mb-2">
                              <AlertTriangle size={16} /> Considerations
                            </h4>
                            <ul className="text-sm text-slate-600 space-y-1 pl-6 list-disc">
                              {analysisResult.concerns.map((concern, i) => (
                                <li key={i}>{concern}</li>
                              ))}
                            </ul>
                          </div>
                        )}
                      </div>

                      {/* Matched Food Item from Database */}
                      {analysisResult.matched_item && (
                        <div className="mt-6 p-4 bg-gradient-to-br from-emerald-50 to-green-50 rounded-xl border-2 border-emerald-200">
                          <h4 className="font-bold text-emerald-800 mb-3 flex items-center gap-2">
                            <CheckCircle size={18} className="text-emerald-600" />
                            Found in NutriDine Menu!
                          </h4>
                          <div className="bg-white rounded-lg p-3 shadow-sm">
                            <div className="flex items-center gap-3 mb-3">
                              <img 
                                src={`https://source.unsplash.com/200x200/?${encodeURIComponent(analysisResult.matched_item.name)},food`}
                                alt={analysisResult.matched_item.name}
                                className="w-16 h-16 rounded-lg object-cover"
                                onError={(e) => {
                                  e.target.src = 'https://images.unsplash.com/photo-1504674900247-0877df9cc836?w=200&h=200&fit=crop';
                                }}
                              />
                              <div className="flex-1">
                                <h5 className="font-bold text-slate-800">{analysisResult.matched_item.name}</h5>
                                <p className="text-sm text-slate-600">{analysisResult.matched_item.restaurant}</p>
                                <p className="text-xs text-slate-500 capitalize">{analysisResult.matched_item.cuisine}</p>
                              </div>
                            </div>
                            <a 
                              href={`/restaurant/${analysisResult.matched_item.item_id}`}
                              className="block w-full bg-emerald-600 hover:bg-emerald-700 text-white text-center py-2.5 rounded-lg font-semibold transition-colors shadow-md hover:shadow-lg"
                            >
                              Order Now from NutriDine
                            </a>
                          </div>
                        </div>
                      )}
                    </div>
                  )}
                </div>
              </div>
            )}
          </div>
        ) : (
          <div className="flex flex-col h-[600px]">
            {/* Chat Area */}
            <div className="flex-1 overflow-y-auto p-6 space-y-4 bg-slate-50">
              {messages.map((msg, idx) => (
                <div key={idx} className={`flex ${msg.role === 'user' ? 'justify-end' : 'justify-start'}`}>
                  <div className={`max-w-[80%] rounded-2xl p-4 ${
                    msg.role === 'user' 
                      ? 'bg-emerald-500 text-white rounded-br-none' 
                      : 'bg-white border border-slate-200 text-slate-700 rounded-bl-none shadow-sm'
                  }`}>
                    <p className="whitespace-pre-wrap">{msg.content}</p>
                    {msg.sources && msg.sources.length > 0 && (
                      <div className="mt-2 pt-2 border-t border-slate-100 text-xs opacity-70 flex gap-2">
                        <span>Sources:</span>
                        {msg.sources.map(s => (
                          <span key={s} className="bg-black/5 px-1.5 rounded">{s}</span>
                        ))}
                      </div>
                    )}
                  </div>
                </div>
              ))}
              {isChatting && (
                <div className="flex justify-start">
                  <div className="bg-white border border-slate-200 rounded-2xl p-4 rounded-bl-none shadow-sm">
                    <div className="flex gap-1">
                      <div className="w-2 h-2 bg-slate-400 rounded-full animate-bounce" style={{animationDelay: '0ms'}}></div>
                      <div className="w-2 h-2 bg-slate-400 rounded-full animate-bounce" style={{animationDelay: '150ms'}}></div>
                      <div className="w-2 h-2 bg-slate-400 rounded-full animate-bounce" style={{animationDelay: '300ms'}}></div>
                    </div>
                  </div>
                </div>
              )}
              <div ref={chatEndRef} />
            </div>

            {/* Input Area */}
            <div className="p-4 bg-white border-t border-slate-100">
              <form onSubmit={handleSendMessage} className="flex gap-2">
                <input
                  type="text"
                  value={inputMessage}
                  onChange={(e) => setInputMessage(e.target.value)}
                  placeholder="Ask about nutrition, diets, or food..."
                  className="flex-1 px-4 py-3 rounded-xl border border-slate-200 focus:outline-none focus:ring-2 focus:ring-emerald-500 focus:border-transparent"
                  disabled={isChatting}
                />
                <button 
                  type="submit" 
                  disabled={!inputMessage.trim() || isChatting}
                  className="bg-emerald-500 text-white p-3 rounded-xl hover:bg-emerald-600 disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
                >
                  <Send size={20} />
                </button>
              </form>
            </div>
          </div>
        )}
      </div>
    </div>
  );
};

export default FoodExaminer;
