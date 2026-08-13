import React, { useState, useEffect, useRef } from 'react';
import { Play, Calendar, Utensils, CheckCircle, Clock, Menu, User, Settings, Info, MapPin, Activity, MessageSquare, Map as MapIcon } from 'lucide-react';
import LiveConsultation from './components/LiveConsultation';
import { VoiceOption, Appointment, FoodOrder, LogEntry, TranscriptEntry, LocationData } from './types';

function App() {
  const [activeSession, setActiveSession] = useState(false);
  const [selectedVoice, setSelectedVoice] = useState<VoiceOption>(VoiceOption.FEMALE);
  
  // Mock initial data with Nigerian context
  const [appointments, setAppointments] = useState<Appointment[]>([
    { id: '1', date: '2025-05-12', time: '14:00', type: 'Meal Plan Review', status: 'confirmed' }
  ]);
  const [orders, setOrders] = useState<FoodOrder[]>([
    { id: '101', restaurant: 'Mama Cass', items: ['Jollof Rice', 'Grilled Chicken', 'Plantain'], total: 4500, status: 'delivering', timestamp: new Date() }
  ]);
  const [logs, setLogs] = useState<LogEntry[]>([]);
  const [transcript, setTranscript] = useState<TranscriptEntry[]>([]);
  const [suggestedLocation, setSuggestedLocation] = useState<LocationData | null>(null);
  const [activeTab, setActiveTab] = useState<'transcript' | 'map'>('transcript');

  const transcriptEndRef = useRef<HTMLDivElement>(null);

  const startSession = () => {
    setActiveSession(true);
    setTranscript([]);
    setSuggestedLocation(null);
    setActiveTab('transcript');
  };
  
  const endSession = () => setActiveSession(false);

  const addAppointment = (appt: Appointment) => {
    setAppointments(prev => [appt, ...prev]);
  };

  const addOrder = (order: FoodOrder) => {
    setOrders(prev => [order, ...prev]);
  };

  const addLog = (entry: LogEntry) => {
    setLogs(prev => [entry, ...prev]);
  };

  const addTranscript = (entry: TranscriptEntry) => {
    setTranscript(prev => [...prev, entry]);
    // Auto-scroll
    setTimeout(() => {
       transcriptEndRef.current?.scrollIntoView({ behavior: 'smooth' });
    }, 100);
  };

  const updateLocation = (loc: LocationData) => {
    setSuggestedLocation(loc);
    setActiveTab('map');
  };

  return (
    <div className="min-h-screen bg-slate-50 text-slate-800 font-sans flex">
      {/* Sidebar */}
      <aside className="w-64 bg-white border-r border-slate-200 hidden md:flex flex-col fixed h-full z-10">
        <div className="p-6 border-b border-slate-100">
          <h1 className="text-xl font-bold flex items-center gap-2 text-emerald-700">
            <div className="w-8 h-8 bg-emerald-100 rounded-lg flex items-center justify-center">
                <span className="text-lg">🇳🇬</span>
            </div>
            NutriVoice
          </h1>
        </div>
        
        <nav className="flex-1 p-4 space-y-1">
          <button className="w-full flex items-center gap-3 px-3 py-2 text-sm font-medium rounded-lg bg-emerald-50 text-emerald-700">
            <Menu className="w-4 h-4" /> Dashboard
          </button>
          <button className="w-full flex items-center gap-3 px-3 py-2 text-sm font-medium rounded-lg text-slate-600 hover:bg-slate-50">
            <Calendar className="w-4 h-4" /> Appointments
          </button>
          <button className="w-full flex items-center gap-3 px-3 py-2 text-sm font-medium rounded-lg text-slate-600 hover:bg-slate-50">
            <Utensils className="w-4 h-4" /> Meal Orders
          </button>
          <button className="w-full flex items-center gap-3 px-3 py-2 text-sm font-medium rounded-lg text-slate-600 hover:bg-slate-50">
            <User className="w-4 h-4" /> Profile
          </button>
        </nav>

        <div className="p-4 border-t border-slate-100">
          <div className="flex items-center gap-3 px-3 py-2">
            <div className="w-8 h-8 rounded-full bg-emerald-100 flex items-center justify-center text-xs font-bold text-emerald-600">
              CA
            </div>
            <div className="text-xs">
              <div className="font-medium text-slate-700">Chidi Adebayo</div>
              <div className="text-slate-400">Lagos, NG</div>
            </div>
          </div>
        </div>
      </aside>

      {/* Main Content */}
      <main className="flex-1 md:ml-64 p-4 md:p-8 overflow-y-auto">
        
        {/* Header (Mobile only) */}
        <header className="md:hidden flex items-center justify-between mb-6">
           <h1 className="text-lg font-bold text-emerald-700 flex items-center gap-2">
             <span>🇳🇬</span> NutriVoice
           </h1>
           <button className="p-2 text-slate-500"><Menu className="w-6 h-6" /></button>
        </header>

        <div className="max-w-6xl mx-auto">
          {activeSession ? (
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 h-[calc(100vh-100px)] animate-fade-in-up">
              
              {/* Left Column: Live Agent */}
              <div className="flex flex-col h-full">
                  <LiveConsultation 
                    voice={selectedVoice} 
                    onEndSession={endSession} 
                    onAppointmentBooked={addAppointment}
                    onFoodOrdered={addOrder}
                    onTranscriptUpdate={addTranscript}
                    onLocationFound={updateLocation}
                    addLog={addLog}
                  />
              </div>

              {/* Right Column: Interaction Details */}
              <div className="flex flex-col h-full bg-white rounded-2xl border border-slate-200 shadow-sm overflow-hidden">
                {/* Tabs */}
                <div className="flex border-b border-slate-100">
                    <button 
                        onClick={() => setActiveTab('transcript')}
                        className={`flex-1 py-3 text-sm font-medium flex items-center justify-center gap-2 ${activeTab === 'transcript' ? 'text-emerald-600 border-b-2 border-emerald-500 bg-emerald-50/30' : 'text-slate-500 hover:bg-slate-50'}`}
                    >
                        <MessageSquare className="w-4 h-4" /> Live Transcript
                    </button>
                    <button 
                        onClick={() => setActiveTab('map')}
                        className={`flex-1 py-3 text-sm font-medium flex items-center justify-center gap-2 ${activeTab === 'map' ? 'text-emerald-600 border-b-2 border-emerald-500 bg-emerald-50/30' : 'text-slate-500 hover:bg-slate-50'}`}
                    >
                        <MapIcon className="w-4 h-4" /> Location Map
                    </button>
                </div>

                {/* Content Area */}
                <div className="flex-1 overflow-hidden relative">
                    {activeTab === 'transcript' ? (
                        <div className="h-full overflow-y-auto p-4 space-y-4 bg-slate-50/50">
                            {transcript.length === 0 && (
                                <div className="h-full flex flex-col items-center justify-center text-slate-400 text-sm">
                                    <MessageSquare className="w-8 h-8 mb-2 opacity-20" />
                                    <p>Conversation will appear here...</p>
                                </div>
                            )}
                            {transcript.map((item, idx) => (
                                <div key={idx} className={`flex ${item.source === 'user' ? 'justify-end' : 'justify-start'}`}>
                                    <div className={`max-w-[85%] p-3 rounded-2xl text-sm ${
                                        item.source === 'user' 
                                            ? 'bg-emerald-600 text-white rounded-br-none' 
                                            : 'bg-white border border-slate-200 text-slate-700 rounded-bl-none shadow-sm'
                                    }`}>
                                        <div className="text-xs opacity-70 mb-1 font-bold">{item.source === 'user' ? 'You' : 'NutriVoice'}</div>
                                        {item.text}
                                    </div>
                                </div>
                            ))}
                            <div ref={transcriptEndRef} />
                        </div>
                    ) : (
                        <div className="h-full bg-slate-100 relative">
                            {suggestedLocation ? (
                                <div className="h-full w-full flex flex-col">
                                    {/* Mock Map View using Google Maps Embed */}
                                    <iframe 
                                        width="100%" 
                                        height="100%" 
                                        frameBorder="0" 
                                        scrolling="no" 
                                        marginHeight={0} 
                                        marginWidth={0} 
                                        src={`https://maps.google.com/maps?q=${suggestedLocation.lat},${suggestedLocation.lng}&hl=en&z=15&output=embed`}
                                        className="flex-1"
                                    ></iframe>
                                    <div className="bg-white p-4 border-t border-slate-200">
                                        <div className="flex items-start gap-3">
                                            <div className="bg-red-50 p-2 rounded-full">
                                                <MapPin className="w-5 h-5 text-red-600" />
                                            </div>
                                            <div>
                                                <h4 className="font-bold text-slate-800">{suggestedLocation.name}</h4>
                                                <p className="text-sm text-slate-500">{suggestedLocation.address}</p>
                                                <button className="mt-2 text-xs bg-emerald-600 text-white px-3 py-1.5 rounded-full">
                                                    Ask to Order Here
                                                </button>
                                            </div>
                                        </div>
                                    </div>
                                </div>
                            ) : (
                                <div className="h-full flex flex-col items-center justify-center text-slate-400 text-sm p-8 text-center">
                                    <MapIcon className="w-10 h-10 mb-3 opacity-20" />
                                    <p>Ask NutriVoice to "find a restaurant near me" to see suggested locations.</p>
                                </div>
                            )}
                        </div>
                    )}
                </div>
              </div>

            </div>
          ) : (
            <div className="space-y-8">
              {/* Welcome Section */}
              <section className="bg-gradient-to-br from-green-600 to-emerald-700 rounded-3xl p-8 text-white shadow-xl shadow-emerald-900/10 relative overflow-hidden">
                <div className="relative z-10 max-w-2xl">
                    <h2 className="text-3xl md:text-4xl font-bold mb-4">Nnọọ, Chidi.</h2>
                    <p className="text-emerald-50 text-lg mb-8 leading-relaxed max-w-lg">
                    Speak with your AI dietitian in English, Igbo, Hausa, or Yoruba. Order healthy meals from local restaurants or book your next check-up.
                    </p>
                    
                    <div className="bg-white/10 backdrop-blur-md rounded-xl p-4 inline-block border border-white/20">
                        <label className="block text-emerald-100 text-xs font-bold uppercase tracking-wider mb-3">Select Voice Agent</label>
                        <div className="flex gap-4">
                            <button 
                                onClick={() => setSelectedVoice(VoiceOption.MALE)}
                                className={`flex items-center gap-2 px-4 py-2 rounded-lg text-sm font-medium transition-colors ${selectedVoice === VoiceOption.MALE ? 'bg-white text-emerald-700 shadow-md' : 'bg-transparent text-white border border-white/30 hover:bg-white/10'}`}
                            >
                                <span className="w-2 h-2 rounded-full bg-current"></span>
                                Male
                            </button>
                            <button 
                                onClick={() => setSelectedVoice(VoiceOption.FEMALE)}
                                className={`flex items-center gap-2 px-4 py-2 rounded-lg text-sm font-medium transition-colors ${selectedVoice === VoiceOption.FEMALE ? 'bg-white text-emerald-700 shadow-md' : 'bg-transparent text-white border border-white/30 hover:bg-white/10'}`}
                            >
                                <span className="w-2 h-2 rounded-full bg-current"></span>
                                Female
                            </button>
                        </div>
                    </div>

                    <div className="mt-8">
                        <button 
                            onClick={startSession}
                            className="bg-white text-emerald-700 px-8 py-4 rounded-full font-bold text-lg shadow-xl hover:shadow-2xl hover:scale-105 transition-all flex items-center gap-3 group"
                        >
                            <div className="w-8 h-8 bg-emerald-100 rounded-full flex items-center justify-center group-hover:bg-emerald-200 transition-colors">
                                <Play className="w-4 h-4 text-emerald-700 fill-current" />
                            </div>
                            Start Consultation
                        </button>
                    </div>
                </div>
                {/* Decorative Elements */}
                <div className="absolute top-0 right-0 -mt-20 -mr-20 w-96 h-96 bg-emerald-500/30 rounded-full blur-3xl"></div>
                <div className="absolute bottom-0 right-10 w-48 h-48 bg-yellow-400/20 rounded-full blur-3xl"></div>
              </section>

              {/* Dashboard Grid */}
              <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
                
                {/* Activity Feed */}
                <div className="lg:col-span-2 space-y-6">
                    <div className="flex items-center justify-between">
                        <h3 className="font-bold text-slate-800 text-lg">Recent Activity</h3>
                        <button className="text-emerald-600 text-sm font-medium hover:underline">View All</button>
                    </div>

                    {logs.length === 0 && appointments.length === 0 && orders.length === 0 && (
                        <div className="bg-white p-8 rounded-2xl border border-slate-200 text-center text-slate-400 flex flex-col items-center">
                            <Info className="w-10 h-10 mb-2 opacity-50" />
                            <p>No activity yet. Start a consultation to book appointments or order food.</p>
                        </div>
                    )}

                    <div className="space-y-4">
                        {appointments.map(appt => (
                            <div key={appt.id} className="bg-white p-4 rounded-xl border border-slate-100 shadow-sm flex items-center gap-4 animate-fade-in transition-all hover:shadow-md">
                                <div className="w-12 h-12 bg-purple-50 rounded-full flex items-center justify-center text-purple-600 shrink-0">
                                    <Calendar className="w-6 h-6" />
                                </div>
                                <div className="flex-1">
                                    <div className="font-semibold text-slate-800">{appt.type}</div>
                                    <div className="text-sm text-slate-500 flex items-center gap-1">
                                        <Clock className="w-3 h-3" /> {appt.date} at {appt.time}
                                    </div>
                                </div>
                                <span className="px-3 py-1 bg-green-100 text-green-700 rounded-full text-xs font-bold capitalize">
                                    {appt.status}
                                </span>
                            </div>
                        ))}

                        {orders.map(order => (
                            <div key={order.id} className="bg-white p-4 rounded-xl border border-slate-100 shadow-sm flex items-center gap-4 animate-fade-in transition-all hover:shadow-md">
                                <div className="w-12 h-12 bg-orange-50 rounded-full flex items-center justify-center text-orange-600 shrink-0">
                                    <Utensils className="w-6 h-6" />
                                </div>
                                <div className="flex-1">
                                    <div className="font-semibold text-slate-800">{order.restaurant}</div>
                                    <div className="text-sm text-slate-500">{order.items.join(', ')}</div>
                                </div>
                                <div className="text-right">
                                    <div className="font-bold text-slate-800">₦{order.total.toLocaleString()}</div>
                                    <span className="text-xs text-orange-600 font-medium capitalize flex items-center justify-end gap-1">
                                       <MapPin className="w-3 h-3" /> {order.status}
                                    </span>
                                </div>
                            </div>
                        ))}
                    </div>
                </div>

                {/* Right Panel: Logs */}
                <div className="space-y-6">
                    <h3 className="font-bold text-slate-800 text-lg">Live Logs</h3>
                    <div className="bg-white rounded-2xl border border-slate-200 p-4 h-96 overflow-y-auto shadow-sm">
                        <ul className="space-y-4">
                            {logs.map((log, i) => (
                                <li key={i} className="text-sm flex gap-3 animate-fade-in">
                                    <span className="text-slate-400 text-xs whitespace-nowrap pt-1 font-mono">
                                        {log.timestamp.toLocaleTimeString([], { hour: '2-digit', minute:'2-digit' })}
                                    </span>
                                    <div className={`flex-1 ${
                                        log.type === 'success' ? 'text-green-600' :
                                        log.type === 'action' ? 'text-blue-600 font-medium' :
                                        'text-slate-600'
                                    }`}>
                                        {log.message}
                                    </div>
                                </li>
                            ))}
                            {logs.length === 0 && (
                                <li className="h-full flex flex-col items-center justify-center text-slate-400 text-center italic opacity-60">
                                    <div className="w-12 h-12 rounded-full bg-slate-50 mb-2 flex items-center justify-center">
                                        <Activity className="w-6 h-6" />
                                    </div>
                                    System ready...<br/>Waiting for consultation
                                </li>
                            )}
                        </ul>
                    </div>
                </div>

              </div>
            </div>
          )}
        </div>
      </main>
      
      {/* Global CSS for simplistic animations */}
      <style>{`
        @keyframes fadeInUp {
            from { opacity: 0; transform: translateY(10px); }
            to { opacity: 1; transform: translateY(0); }
        }
        .animate-fade-in-up {
            animation: fadeInUp 0.4s ease-out forwards;
        }
        .animate-fade-in {
             animation: fadeInUp 0.3s ease-out forwards;
        }
      `}</style>
    </div>
  );
}

export default App;