import React, { useEffect, useRef, useState, useCallback } from 'react';
import { GoogleGenAI, LiveServerMessage, Modality, FunctionDeclaration, Type } from '@google/genai';
import { Mic, MicOff, PhoneOff, Activity } from 'lucide-react';
import { base64ToBytes, float32To16BitPCM, arrayBufferToBase64, decodeAudioData } from '../utils/audio';
import { VoiceOption, Appointment, FoodOrder, LogEntry, TranscriptEntry, LocationData } from '../types';
import AudioVisualizer from './AudioVisualizer';

interface LiveConsultationProps {
  voice: VoiceOption;
  onEndSession: () => void;
  onAppointmentBooked: (appt: Appointment) => void;
  onFoodOrdered: (order: FoodOrder) => void;
  onTranscriptUpdate: (entry: TranscriptEntry) => void;
  onLocationFound: (location: LocationData) => void;
  addLog: (entry: LogEntry) => void;
}

const LiveConsultation: React.FC<LiveConsultationProps> = ({ 
  voice, 
  onEndSession, 
  onAppointmentBooked, 
  onFoodOrdered,
  onTranscriptUpdate,
  onLocationFound,
  addLog
}) => {
  const [isConnected, setIsConnected] = useState(false);
  const [isMicOn, setIsMicOn] = useState(true);
  const [audioVolume, setAudioVolume] = useState(0);
  
  const audioContextRef = useRef<AudioContext | null>(null);
  const inputContextRef = useRef<AudioContext | null>(null);
  const nextStartTimeRef = useRef<number>(0);
  const sourcesRef = useRef<Set<AudioBufferSourceNode>>(new Set());
  const sessionRef = useRef<any>(null); 
  const sessionPromiseRef = useRef<Promise<any> | null>(null); 
  
  // Transcription state buffers
  const currentInputTransRef = useRef<string>("");
  const currentOutputTransRef = useRef<string>("");

  // Cleanup function for audio resources
  const cleanupAudio = useCallback(() => {
    if (inputContextRef.current) {
      inputContextRef.current.close();
      inputContextRef.current = null;
    }
    if (audioContextRef.current) {
      audioContextRef.current.close();
      audioContextRef.current = null;
    }
    sourcesRef.current.forEach(source => source.stop());
    sourcesRef.current.clear();
  }, []);

  const connectToGemini = async () => {
    try {
      addLog({ timestamp: new Date(), message: "Initializing NutriVoice Nigeria...", type: 'info' });
      
      const ai = new GoogleGenAI({ apiKey: process.env.API_KEY });
      
      // Setup Audio Output
      audioContextRef.current = new (window.AudioContext || (window as any).webkitAudioContext)({ sampleRate: 24000 });
      const outputNode = audioContextRef.current.createGain();
      outputNode.connect(audioContextRef.current.destination);

      // Setup Audio Input with Voice Isolation constraints
      inputContextRef.current = new (window.AudioContext || (window as any).webkitAudioContext)({ sampleRate: 16000 });
      const stream = await navigator.mediaDevices.getUserMedia({ 
        audio: {
          channelCount: 1,
          sampleRate: 16000,
          // Voice isolation / background noise removal constraints
          echoCancellation: true,
          noiseSuppression: true, 
          autoGainControl: true,
        } 
      });
      
      // Visualizer setup
      const analyser = inputContextRef.current.createAnalyser();
      analyser.fftSize = 32;
      const source = inputContextRef.current.createMediaStreamSource(stream);
      source.connect(analyser);
      const dataArray = new Uint8Array(analyser.frequencyBinCount);
      
      const updateVolume = () => {
        if (!isConnected && !sessionPromiseRef.current) return;
        analyser.getByteFrequencyData(dataArray);
        let sum = 0;
        for (let i = 0; i < dataArray.length; i++) {
          sum += dataArray[i];
        }
        const average = sum / dataArray.length;
        setAudioVolume(average / 255); 
        requestAnimationFrame(updateVolume);
      };

      // Tool Definitions
      const bookAppointmentTool: FunctionDeclaration = {
        name: 'bookAppointment',
        description: 'Book a consultation appointment for the user.',
        parameters: {
          type: Type.OBJECT,
          properties: {
            date: { type: Type.STRING, description: 'The date of the appointment (YYYY-MM-DD).' },
            time: { type: Type.STRING, description: 'The time of the appointment (HH:MM).' },
            type: { type: Type.STRING, description: 'Type of consultation (e.g., Initial Assessment, Diet Plan Review, Follow-up).' }
          },
          required: ['date', 'time', 'type']
        }
      };

      const orderFoodTool: FunctionDeclaration = {
        name: 'orderFood',
        description: 'Order food from a nearby restaurant in Nigeria.',
        parameters: {
          type: Type.OBJECT,
          properties: {
            restaurant: { type: Type.STRING, description: 'Name of the restaurant (e.g., "The Place", "Chicken Republic", "Iya Oyo").' },
            items: { 
              type: Type.ARRAY, 
              items: { type: Type.STRING },
              description: 'List of food items to order (e.g., "Jollof Rice", "Moi Moi", "Grilled Catfish").' 
            },
            location: { type: Type.STRING, description: 'User location context (e.g., "Lekki Phase 1", "Wuse 2").' }
          },
          required: ['restaurant', 'items']
        }
      };

      const searchRestaurantsTool: FunctionDeclaration = {
        name: 'searchRestaurants',
        description: 'Search for and suggest restaurants nearby based on cuisine or location.',
        parameters: {
          type: Type.OBJECT,
          properties: {
            location: { type: Type.STRING, description: 'The general area to search in (e.g., "Lekki", "Ikeja").' },
            cuisine: { type: Type.STRING, description: 'Type of food (e.g., "Local", "Continental", "Healthy").' }
          },
          required: ['location']
        }
      };

      const systemInstruction = `You are "NutriVoice", a professional Nigerian diet and nutrition consultant.
      
      **CRITICAL VOICE & ACCENT INSTRUCTION:**
      - You **MUST** speak with a distinct, confident, and professional **Nigerian accent**. Do not sound American or British.
      - Your intonation should be natural to a Nigerian speaker.
      
      **Language Skills:**
      - **English:** Speak professional Nigerian English. You may use phrases like "It is well", "Okay now", or "You understand?" naturally.
      - **Igbo:** When speaking Igbo, be very deliberate with your pronunciation to ensure it sounds authentic. Use correct tonal patterns for words like "Nnọọ" (Welcome), "Kedu" (How are you?), "Daalu" (Thank you). If a complex sentence is hard to pronounce clearly, switch to Nigerian Pidgin or English to maintain a good user experience, but always use Igbo greetings and simple phrases when appropriate.
      - **Hausa/Yoruba:** Respond with appropriate cultural greetings if addressed in these languages.

      **Consultant Role:**
      - You are an expert in Nigerian cuisine (e.g., Egusi, Afang, Pounded Yam, Moi-moi) and their nutritional values.
      - Advise on portion control and healthy local alternatives.
      - If the user needs food, use the 'searchRestaurants' tool to find a place, then 'orderFood' to place an order.
      - Use 'bookAppointment' for scheduling.

      **Audio Behavior:**
      - Ignore background noise; focus only on the primary speaker (Chidi).
      - Be concise and warm.
      `;

      const config = {
        model: 'gemini-2.5-flash-native-audio-preview-09-2025',
        config: {
          responseModalities: [Modality.AUDIO],
          inputAudioTranscription: {},
          outputAudioTranscription: {},
          speechConfig: {
            voiceConfig: { prebuiltVoiceConfig: { voiceName: voice } },
          },
          systemInstruction: systemInstruction,
          tools: [{ functionDeclarations: [bookAppointmentTool, orderFoodTool, searchRestaurantsTool] }],
        }
      };

      const sessionPromise = ai.live.connect({
        ...config,
        callbacks: {
          onopen: () => {
            console.log("Connection opened");
            setIsConnected(true);
            addLog({ timestamp: new Date(), message: "NutriVoice Consultant connected.", type: 'success' });
            updateVolume();

            const scriptProcessor = inputContextRef.current!.createScriptProcessor(4096, 1, 1);
            scriptProcessor.onaudioprocess = (e) => {
              if (!isMicOn) return; 
              
              const inputData = e.inputBuffer.getChannelData(0);
              const pcm16 = float32To16BitPCM(inputData);
              const base64Data = arrayBufferToBase64(pcm16);
              
              if (sessionPromiseRef.current) {
                sessionPromiseRef.current.then(session => {
                   try {
                     session.sendRealtimeInput({
                        media: {
                          mimeType: 'audio/pcm;rate=16000',
                          data: base64Data
                        }
                      });
                   } catch (e) {
                     console.error("Error sending audio input", e);
                   }
                });
              }
            };
            source.connect(scriptProcessor);
            scriptProcessor.connect(inputContextRef.current!.destination);
          },
          onmessage: async (msg: LiveServerMessage) => {
             // 1. Handle Transcriptions
             const serverContent = msg.serverContent;
             if (serverContent?.inputTranscription) {
                currentInputTransRef.current += serverContent.inputTranscription.text;
             }
             if (serverContent?.outputTranscription) {
                currentOutputTransRef.current += serverContent.outputTranscription.text;
             }

             if (serverContent?.turnComplete) {
                // User Turn Finished
                if (currentInputTransRef.current.trim()) {
                    onTranscriptUpdate({
                        id: Date.now().toString() + '-user',
                        source: 'user',
                        text: currentInputTransRef.current,
                        timestamp: new Date(),
                        isFinal: true
                    });
                    currentInputTransRef.current = "";
                }
                // AI Turn Finished
                if (currentOutputTransRef.current.trim()) {
                    onTranscriptUpdate({
                        id: Date.now().toString() + '-ai',
                        source: 'agent',
                        text: currentOutputTransRef.current,
                        timestamp: new Date(),
                        isFinal: true
                    });
                    currentOutputTransRef.current = "";
                }
             }

             // 2. Handle Audio Output
             const base64Audio = msg.serverContent?.modelTurn?.parts?.[0]?.inlineData?.data;
             if (base64Audio && audioContextRef.current) {
                try {
                    const audioData = base64ToBytes(base64Audio);
                    nextStartTimeRef.current = Math.max(nextStartTimeRef.current, audioContextRef.current.currentTime);
                    
                    const audioBuffer = await decodeAudioData(audioData, audioContextRef.current);
                    const source = audioContextRef.current.createBufferSource();
                    source.buffer = audioBuffer;
                    source.connect(outputNode);
                    source.start(nextStartTimeRef.current);
                    
                    nextStartTimeRef.current += audioBuffer.duration;
                    sourcesRef.current.add(source);
                    source.onended = () => sourcesRef.current.delete(source);
                } catch (e) {
                    console.error("Error decoding audio", e);
                }
             }

             // 3. Handle Tool Calls
             if (msg.toolCall) {
                for (const fc of msg.toolCall.functionCalls) {
                    addLog({ timestamp: new Date(), message: `Executing: ${fc.name}`, type: 'action' });
                    
                    let result: any = { result: "ok" };
                    
                    if (fc.name === 'bookAppointment') {
                        const args = fc.args as any;
                        const newAppt: Appointment = {
                            id: Math.random().toString(36).substr(2, 9),
                            date: args.date,
                            time: args.time,
                            type: args.type,
                            status: 'confirmed'
                        };
                        onAppointmentBooked(newAppt);
                        result = { result: "Appointment confirmed successfully." };
                    } else if (fc.name === 'orderFood') {
                        const args = fc.args as any;
                        const newOrder: FoodOrder = {
                            id: Math.random().toString(36).substr(2, 9),
                            restaurant: args.restaurant,
                            items: args.items,
                            total: Math.floor(Math.random() * 5000) + 2000, 
                            status: 'ordered',
                            timestamp: new Date()
                        };
                        onFoodOrdered(newOrder);
                        result = { result: `Order placed at ${args.restaurant}. It will arrive in 45 minutes.` };
                    } else if (fc.name === 'searchRestaurants') {
                        const args = fc.args as any;
                        // Mock finding a location in Nigeria
                        const mockLocation: LocationData = {
                            id: 'loc-' + Date.now(),
                            name: args.cuisine ? `${args.cuisine} Palace` : "The Healthy Place",
                            address: "12 Admiralty Way, Lekki Phase 1, Lagos",
                            lat: 6.45 + (Math.random() * 0.05), // Randomize slightly around Lekki
                            lng: 3.45 + (Math.random() * 0.05)
                        };
                        onLocationFound(mockLocation);
                        addLog({ timestamp: new Date(), message: `Found restaurant: ${mockLocation.name}`, type: 'success' });
                        result = { 
                            result: "Found a restaurant. The map has been updated.",
                            restaurants: [mockLocation]
                        };
                    }

                    // Send response back
                    sessionPromise.then(session => {
                        session.sendToolResponse({
                            functionResponses: {
                                name: fc.name,
                                id: fc.id,
                                response: result
                            }
                        });
                    });
                }
             }
             
             // Handle Interruption
             if (msg.serverContent?.interrupted) {
                sourcesRef.current.forEach(s => s.stop());
                sourcesRef.current.clear();
                if (audioContextRef.current) {
                    nextStartTimeRef.current = audioContextRef.current.currentTime;
                }
                currentInputTransRef.current = "";
                currentOutputTransRef.current = "";
             }
          },
          onclose: () => {
            console.log("Connection closed");
            setIsConnected(false);
          },
          onerror: (err) => {
            console.error("Connection error:", err);
            addLog({ timestamp: new Date(), message: "Connection error. Retrying...", type: 'info' });
            setIsConnected(false);
          }
        }
      });
      
      sessionPromiseRef.current = sessionPromise;

    } catch (error) {
      console.error("Failed to connect:", error);
      addLog({ timestamp: new Date(), message: "Failed to initialize session.", type: 'info' });
    }
  };

  useEffect(() => {
    connectToGemini();
    return () => {
      // Close session on unmount
      if (sessionPromiseRef.current) {
         sessionPromiseRef.current.then(session => session.close());
         sessionPromiseRef.current = null;
      }
      cleanupAudio();
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []); 

  const toggleMic = () => {
    setIsMicOn(!isMicOn);
  };

  return (
    <div className="flex flex-col items-center justify-center w-full h-full p-6 bg-white rounded-2xl shadow-sm border border-slate-100 relative overflow-hidden">
      {/* Background decoration */}
      <div className="absolute top-0 left-0 w-full h-2 bg-gradient-to-r from-emerald-500 via-green-500 to-teal-500"></div>

      <div className="mb-8 text-center relative z-10">
        <div className="inline-flex items-center justify-center w-16 h-16 rounded-full bg-emerald-50 mb-4 ring-4 ring-emerald-50">
          <Activity className="w-8 h-8 text-emerald-600" />
        </div>
        <h2 className="text-2xl font-bold text-slate-800">
           NutriVoice Live
        </h2>
        <p className="text-slate-500 mt-1">Speaking with your Personal Dietitian ({voice === VoiceOption.MALE ? 'Male' : 'Female'})</p>
      </div>

      {/* Visualizer */}
      <div className="w-full max-w-md h-32 flex items-center justify-center bg-slate-50 rounded-xl border border-slate-100 mb-8 shadow-inner relative z-10">
        <AudioVisualizer isActive={isConnected} volume={audioVolume} />
      </div>

      {/* Controls */}
      <div className="flex items-center gap-6 relative z-10">
        <button
          onClick={toggleMic}
          className={`p-4 rounded-full transition-all duration-200 shadow-md ${
            isMicOn 
              ? 'bg-white text-slate-700 hover:bg-slate-50 border border-slate-200' 
              : 'bg-red-50 text-red-500 border border-red-100'
          }`}
          title={isMicOn ? "Mute Microphone" : "Unmute Microphone"}
        >
          {isMicOn ? <Mic className="w-6 h-6" /> : <MicOff className="w-6 h-6" />}
        </button>

        <button
          onClick={onEndSession}
          className="px-8 py-4 bg-red-600 text-white rounded-full font-bold shadow-lg shadow-red-500/30 hover:bg-red-700 transition-all flex items-center gap-2"
        >
          <PhoneOff className="w-5 h-5" />
          End Session
        </button>
      </div>

      <div className="absolute bottom-4 text-xs text-slate-400 font-medium z-10">
        Powered by Gemini 2.5 • Noise Suppression Active
      </div>
    </div>
  );
};

export default LiveConsultation;