/**
 * App Settings Store
 * Manages theme, notifications, and app preferences
 */
import { create } from 'zustand';
import { persist } from 'zustand/middleware';

export const useAppSettingsStore = create(
  persist(
    (set, get) => ({
      // Theme settings
      theme: 'light', // 'light' | 'dark' | 'system'
      accentColor: 'orange',
      
      // AI Assistant settings
      aiName: 'Ndu',
      aiCharacter: 'receptionist', // matches voice personality
      
      // Notification settings
      notifications: {
        email: true,
        push: false,
        inApp: true,
        orderUpdates: true,
        healthTips: false,
        marketing: false
      },
      
      // App settings
      language: 'en',
      defaultPage: '/dashboard',
      
      // Actions
      setTheme: (theme) => {
        set({ theme });
        // Apply theme to document
        if (theme === 'dark') {
          document.documentElement.classList.add('dark');
        } else {
          document.documentElement.classList.remove('dark');
        }
      },
      
      setAccentColor: (color) => set({ accentColor: color }),
      
      setAIName: (name) => set({ aiName: name }),
      
      setAICharacter: (character) => set({ aiCharacter: character }),
      
      updateNotifications: (updates) => set((state) => ({
        notifications: { ...state.notifications, ...updates }
      })),
      
      setLanguage: (language) => set({ language }),
      
      setDefaultPage: (page) => set({ defaultPage: page }),
      
      resetToDefaults: () => set({
        theme: 'light',
        accentColor: 'orange',
        aiName: 'Ndu',
        aiCharacter: 'receptionist',
        notifications: {
          email: true,
          push: false,
          inApp: true,
          orderUpdates: true,
          healthTips: false,
          marketing: false
        },
        language: 'en',
        defaultPage: '/dashboard'
      })
    }),
    {
      name: 'app-settings',
      partialize: (state) => ({
        theme: state.theme,
        accentColor: state.accentColor,
        aiName: state.aiName,
        aiCharacter: state.aiCharacter,
        notifications: state.notifications,
        language: state.language,
        defaultPage: state.defaultPage
      })
    }
  )
);

// Apply theme on initial load
if (typeof window !== 'undefined') {
  const stored = localStorage.getItem('app-settings');
  if (stored) {
    const { state } = JSON.parse(stored);
    if (state.theme === 'dark') {
      document.documentElement.classList.add('dark');
    } else if (state.theme === 'system') {
      // Check system preference
      if (window.matchMedia('(prefers-color-scheme: dark)').matches) {
        document.documentElement.classList.add('dark');
      }
    }
  }
}
