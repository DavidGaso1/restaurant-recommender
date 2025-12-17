import { create } from 'zustand'
import { persist } from 'zustand/middleware'
import axios from 'axios'

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'

export const useAuthStore = create((set, get) => ({
  user: null,
  token: localStorage.getItem('auth_token'),
  isLoading: false,

  setUser: (user) => {
    if (user) {
      localStorage.setItem('user', JSON.stringify(user))
    } else {
      localStorage.removeItem('user')
    }
    set({ user })
  },

  setToken: (token) => {
    if (token) {
      localStorage.setItem('auth_token', token)
    } else {
      localStorage.removeItem('auth_token')
    }
    set({ token })
  },

  setLoading: (loading) => set({ isLoading: loading }),

  // Initialize user from localStorage on app start
  initAuth: async () => {
    const token = localStorage.getItem('auth_token')
    const userStr = localStorage.getItem('user')
    
    if (token && userStr) {
      try {
        const user = JSON.parse(userStr)
        set({ user, token })
        
        // Validate token with backend
        if (!token.startsWith('mock_')) {
          const response = await axios.get(`${API_URL}/api/auth/me`, {
            headers: { Authorization: `Bearer ${token}` }
          })
          
          if (response.data.user) {
            set({ user: response.data.user })
          }
        }
      } catch (error) {
        // Token invalid, clear auth
        localStorage.removeItem('auth_token')
        localStorage.removeItem('user')
        set({ user: null, token: null })
      }
    }
  },

  // Email Login
  login: async (email, password) => {
    set({ isLoading: true })
    try {
      const formData = new URLSearchParams();
      formData.append('username', email);
      formData.append('password', password);

      const response = await axios.post(`${API_URL}/api/auth/login`, formData, {
        headers: { 'Content-Type': 'application/x-www-form-urlencoded' }
      })
      
      const { user, token } = response.data
      
      get().setUser(user)
      get().setToken(token)
      
      set({ isLoading: false })
      return response.data
    } catch (error) {
      console.warn('Backend login failed, using mock fallback for testing', error);
      // Mock fallback for testing
      const mockUser = {
        id: 'user_' + Date.now(),
        name: 'Test User',
        email: email,
        auth_provider: 'email',
        avatar: 'https://ui-avatars.com/api/?name=Test+User&background=random',
        onboarding_completed: true,
        email_verified: false,
        phone_verified: false
      }
      const mockToken = 'mock_token_' + Date.now()
      
      get().setUser(mockUser)
      get().setToken(mockToken)
      set({ isLoading: false })
      return { user: mockUser, token: mockToken }
    }
  },

  // Google OAuth Login
  googleLogin: async () => {
    set({ isLoading: true })
    try {
      // In production, this would open OAuth popup
      // For now, we'll simulate with a mock user
      const mockUser = {
        id: 'google_' + Date.now(),
        name: 'Google User',
        email: 'user@gmail.com',
        auth_provider: 'google',
        avatar: 'https://ui-avatars.com/api/?name=Google+User&background=4285f4&color=fff'
      }
      
      const mockToken = 'mock_google_token_' + Date.now()
      
      get().setUser(mockUser)
      get().setToken(mockToken)
      
      // TODO: Replace with actual Google OAuth flow
      // window.location.href = `${API_URL}/api/auth/google`
      
      set({ isLoading: false })
    } catch (error) {
      set({ isLoading: false })
      throw new Error(error.response?.data?.detail || 'Google sign in failed')
    }
  },

  // Apple Sign In
  appleLogin: async () => {
    set({ isLoading: true })
    try {
      // In production, this would use Apple Sign In SDK
      const mockUser = {
        id: 'apple_' + Date.now(),
        name: 'Apple User',
        email: 'user@privaterelay.appleid.com',
        auth_provider: 'apple',
        avatar: 'https://ui-avatars.com/api/?name=Apple+User&background=000000&color=fff'
      }
      
      const mockToken = 'mock_apple_token_' + Date.now()
      
      get().setUser(mockUser)
      get().setToken(mockToken)
      
      // TODO: Replace with actual Apple Sign In flow
      
      set({ isLoading: false })
    } catch (error) {
      set({ isLoading: false })
      throw new Error(error.response?.data?.detail || 'Apple sign in failed')
    }
  },

  // Send OTP to phone number
  sendOTP: async (phoneNumber) => {
    set({ isLoading: true })
    try {
      const response = await axios.post(`${API_URL}/api/auth/phone/send-otp`, {
        phone_number: phoneNumber
      })
      
      set({ isLoading: false })
      return response.data
    } catch (error) {
      set({ isLoading: false })
      throw new Error(error.response?.data?.detail || 'Failed to send verification code')
    }
  },

  // Verify OTP and login
  verifyOTP: async (phoneNumber, otp) => {
    set({ isLoading: true })
    try {
      const response = await axios.post(`${API_URL}/api/auth/phone/verify-otp`, {
        phone_number: phoneNumber,
        otp: otp
      })
      
      const { user, token } = response.data
      
      get().setUser(user)
      get().setToken(token)
      
      set({ isLoading: false })
      return response.data
    } catch (error) {
      set({ isLoading: false })
      throw new Error(error.response?.data?.detail || 'Invalid verification code')
    }
  },

  // Register new user
  register: async (userData) => {
    set({ isLoading: true })
    try {
      const response = await axios.post(`${API_URL}/api/auth/register`, {
        name: userData.name,
        email: userData.email,
        phone: userData.phone,
        password: userData.password,
        auth_provider: 'email'
      })
      
      const { user, token } = response.data
      
      get().setUser(user)
      get().setToken(token)
      
      set({ isLoading: false })
      return response.data
    } catch (error) {
      set({ isLoading: false })
      throw new Error(error.response?.data?.detail || 'Registration failed')
    }
  },

  // Update user profile
  updateUser: async (updates) => {
    const { user, token } = get()
    if (!user || !token) return
    
    set({ isLoading: true })
    
    // Handle mock user update
    if (token.startsWith('mock_')) {
      const updatedUser = { ...user, ...updates }
      get().setUser(updatedUser)
      set({ isLoading: false })
      return
    }

    try {
      const response = await axios.patch(
        `${API_URL}/api/users/${user.id}`,
        updates,
        { headers: { Authorization: `Bearer ${token}` } }
      )
      
      get().setUser(response.data.user)
      set({ isLoading: false })
    } catch (error) {
      set({ isLoading: false })
      throw new Error(error.response?.data?.detail || 'Failed to update profile')
    }
  },

  // Logout
  logout: () => {
    localStorage.removeItem('auth_token')
    localStorage.removeItem('user')
    set({ user: null, token: null })
  }
}))

export const useRecommendationStore = create((set) => ({
  recommendations: [],
  trending: [],
  loading: false,
  error: null,

  setRecommendations: (recs) => set({ recommendations: recs }),
  setTrending: (trending) => set({ trending }),
  setLoading: (loading) => set({ loading }),
  setError: (error) => set({ error }),

  reset: () => set({ recommendations: [], trending: [], error: null })
}))

export const useRestaurantStore = create((set) => ({
  restaurants: [],
  selectedRestaurant: null,
  loading: false,
  filters: {
    dietary: null,
    rating: 0,
    priceRange: null
  },

  setRestaurants: (restaurants) => set({ restaurants }),
  setSelectedRestaurant: (restaurant) => set({ selectedRestaurant: restaurant }),
  setLoading: (loading) => set({ loading }),
  setFilters: (filters) => set((state) => ({ filters: { ...state.filters, ...filters } }))
}))

export const useChatStore = create((set, get) => ({
  messages: [],
  sessionId: `session_${Date.now()}`,
  isLoading: false,
  
  addMessage: (message) => set((state) => ({ messages: [...state.messages, message] })),
  
  setMessages: (messages) => set({ messages }),
  
  setLoading: (loading) => set({ isLoading: loading }),
  
  resetChat: () => set({ 
    messages: [], 
    sessionId: `session_${Date.now()}`,
    isLoading: false 
  }),

  // Send message to AI
  sendMessage: async (text, user) => {
    const { messages, sessionId } = get();
    if (!text.trim()) return;

    const userMessage = {
      id: Date.now(),
      role: 'user',
      sender: 'user',
      text: text,
      content: text, // For compatibility
      timestamp: new Date().toISOString()
    };

    set((state) => ({ 
      messages: [...state.messages, userMessage],
      isLoading: true 
    }));

    try {
      const response = await axios.post(`${API_URL}/api/chat`, {
        question: text,
        user_profile: user ? {
          user_id: user.id,
          name: user.name,
          dietary_preferences: user.dietary_preferences || [],
          allergies: user.allergies || [],
          current_plan: get().userPlan || null
        } : null,
        session_id: sessionId
      });

      const aiResponse = {
        id: Date.now() + 1,
        role: 'assistant',
        sender: 'ai',
        text: response.data.answer || "I'm sorry, I couldn't generate a response.",
        content: response.data.answer || "I'm sorry, I couldn't generate a response.", // For compatibility
        timestamp: new Date().toISOString(),
        ragUsed: response.data.rag_used,
        sources: response.data.source
      };
      
      set((state) => ({ 
        messages: [...state.messages, aiResponse],
        isLoading: false 
      }));
    } catch (error) {
      console.error('Chat error:', error);
      const errorResponse = {
        id: Date.now() + 1,
        role: 'assistant',
        sender: 'ai',
        text: "I encountered an error connecting to the server. Please try again later.",
        content: "I encountered an error connecting to the server. Please try again later.",
        timestamp: new Date().toISOString(),
        isError: true
      };
      set((state) => ({ 
        messages: [...state.messages, errorResponse],
        isLoading: false 
      }));
    }
  },

  // Analyze Image
  analyzeImage: async (file) => {
    set({ isLoading: true });
    
    // Add user message with image placeholder
    const userMessage = {
      id: Date.now(),
      role: 'user',
      sender: 'user',
      text: `Analyzed image: ${file.name}`,
      content: `Analyzed image: ${file.name}`,
      timestamp: new Date().toISOString(),
      isImage: true,
      imageUrl: URL.createObjectURL(file)
    };
    
    set((state) => ({ messages: [...state.messages, userMessage] }));

    try {
      const formData = new FormData();
      formData.append('file', file);

      const response = await axios.post(`${API_URL}/api/analyze/image`, formData, {
        headers: { 'Content-Type': 'multipart/form-data' }
      });

      const analysis = response.data;
      const aiResponse = {
        id: Date.now() + 1,
        role: 'assistant',
        sender: 'ai',
        text: `**Analysis for ${analysis.food_name}:**\n\n${analysis.description}\n\n**Health Score:** ${analysis.health_score}/100\n**Calories:** ${analysis.nutritional_info.calories}\n**Protein:** ${analysis.nutritional_info.protein}g`,
        content: `**Analysis for ${analysis.food_name}:**\n\n${analysis.description}\n\n**Health Score:** ${analysis.health_score}/100\n**Calories:** ${analysis.nutritional_info.calories}\n**Protein:** ${analysis.nutritional_info.protein}g`,
        timestamp: new Date().toISOString(),
        isAnalysis: true,
        analysisData: analysis
      };

      set((state) => ({ 
        messages: [...state.messages, aiResponse],
        isLoading: false 
      }));
    } catch (error) {
      console.error('Image analysis error:', error);
      const errorResponse = {
        id: Date.now() + 1,
        role: 'assistant',
        sender: 'ai',
        text: "Failed to analyze image. Please try again.",
        content: "Failed to analyze image. Please try again.",
        timestamp: new Date().toISOString(),
        isError: true
      };
      set((state) => ({ 
        messages: [...state.messages, errorResponse],
        isLoading: false 
      }));
    }
  }
}))

export const useUserPlanStore = create(
  persist(
    (set) => ({
      userPlan: {
        type: 'High Protein & Low Carb',
        dailyCalories: 2000,
        goal: 'Weight Loss'
      },
      setUserPlan: (plan) => set({ userPlan: plan }),
      updateDailyCalories: (calories) => set((state) => ({ 
        userPlan: { ...state.userPlan, dailyCalories: calories } 
      })),
      updatePlanType: (type) => set((state) => ({ 
        userPlan: { ...state.userPlan, type: type } 
      })),
      updateGoal: (goal) => set((state) => ({ 
        userPlan: { ...state.userPlan, goal: goal } 
      }))
    }),
    {
      name: 'user-plan-storage', // unique name
    }
  )
)


// ==================== Onboarding Store ====================

export const useOnboardingStore = create(
  persist(
    (set, get) => ({
      currentStep: 1,
      stage1Data: {
        health_goal: '',
        current_weight: '',
        target_weight: '',
        height: '',
        activity_level: '',
        health_conditions: []
      },
      stage2Data: {
        dietary_styles: [],
        allergies: [],
        disliked_foods: [],
        favorite_cuisines: []
      },
      stage3Data: {
        meal_frequency: 3,
        cooking_frequency: '',
        time_constraints: [],
        hydration_level: ''
      },
      isComplete: false,
      isSubmitting: false,

      setCurrentStep: (step) => set({ currentStep: step }),

      setStage1: (data) => set({ stage1Data: { ...get().stage1Data, ...data } }),

      setStage2: (data) => set({ stage2Data: { ...get().stage2Data, ...data } }),

      setStage3: (data) => set({ stage3Data: { ...get().stage3Data, ...data } }),

      nextStep: () => set((state) => ({ currentStep: Math.min(state.currentStep + 1, 3) })),

      prevStep: () => set((state) => ({ currentStep: Math.max(state.currentStep - 1, 1) })),

      submitOnboarding: async (userId) => {
        set({ isSubmitting: true });
        try {
          const { stage1Data, stage2Data, stage3Data } = get();

          // Submit Stage 1
          await axios.post(`${API_URL}/api/onboarding/stage1`, {
            user_id: userId,
            ...stage1Data
          });

          // Submit Stage 2
          await axios.post(`${API_URL}/api/onboarding/stage2`, {
            user_id: userId,
            ...stage2Data
          });

          // Submit Stage 3
          await axios.post(`${API_URL}/api/onboarding/stage3`, {
            user_id: userId,
            ...stage3Data
          });

          // Mark as complete
          await axios.post(`${API_URL}/api/onboarding/complete`, {
            user_id: userId
          });

          set({ isComplete: true, isSubmitting: false });
          
          // Update user in auth store to reflect onboarding completion
          const authStore = useAuthStore.getState();
          if (authStore.user) {
            authStore.setUser({ ...authStore.user, onboarding_completed: true });
          }

          return { success: true };
        } catch (error) {
          console.error('Onboarding submission error:', error);
          set({ isSubmitting: false });
          return { success: false, error: error.message };
        }
      },

      resetOnboarding: () => set({
        currentStep: 1,
        stage1Data: {
          health_goal: '',
          current_weight: '',
          target_weight: '',
          height: '',
          activity_level: '',
          health_conditions: []
        },
        stage2Data: {
          dietary_styles: [],
          allergies: [],
          disliked_foods: [],
          favorite_cuisines: []
        },
        stage3Data: {
          meal_frequency: 3,
          cooking_frequency: '',
          time_constraints: [],
          hydration_level: ''
        },
        isComplete: false,
        isSubmitting: false
      })
    }),
    {
      name: 'onboarding-storage',
    }
  )
);



// ==================== Favorite Store ====================

export const useFavoriteStore = create(
  persist(
    (set, get) => ({
      favorites: [],
      
      addFavorite: (item) => {
        const current = get().favorites;
        if (!current.find(i => i.item_id === item.item_id)) {
          set({ favorites: [...current, item] });
        }
      },
      
      removeFavorite: (itemId) => {
        set({
          favorites: get().favorites.filter(i => i.item_id !== itemId)
        });
      },
      
      isFavorite: (itemId) => {
        return !!get().favorites.find(i => i.item_id === itemId);
      },
      
      toggleFavorite: (item) => {
        const { isFavorite, addFavorite, removeFavorite } = get();
        if (isFavorite(item.item_id)) {
          removeFavorite(item.item_id);
        } else {
          addFavorite(item);
        }
      }
    }),
    {
      name: 'favorite-storage',
    }
  )
);
