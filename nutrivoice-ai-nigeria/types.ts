export interface Appointment {
  id: string;
  date: string;
  time: string;
  type: string;
  status: 'confirmed' | 'pending';
}

export interface FoodOrder {
  id: string;
  restaurant: string;
  items: string[];
  total: number;
  status: 'ordered' | 'delivering';
  timestamp: Date;
}

export enum VoiceOption {
  MALE = 'Fenrir',
  FEMALE = 'Kore', // Using Kore as the professional female voice
}

export interface LogEntry {
  timestamp: Date;
  message: string;
  type: 'info' | 'success' | 'action';
}

export interface TranscriptEntry {
  id: string;
  source: 'user' | 'agent';
  text: string;
  timestamp: Date;
  isFinal: boolean;
}

export interface LocationData {
  id: string;
  name: string;
  address: string;
  lat: number;
  lng: number;
}