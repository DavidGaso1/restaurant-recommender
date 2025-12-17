import axios from 'axios'

const API_BASE = import.meta.env.VITE_API_URL || 'http://localhost:8000/api'

const axiosInstance = axios.create({
  baseURL: API_BASE,
  headers: {
    'Content-Type': 'application/json',
  }
})

// Add token to requests if available
axiosInstance.interceptors.request.use((config) => {
  const token = localStorage.getItem('auth_token')
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

// Handle responses and errors
axiosInstance.interceptors.response.use(
  (response) => response.data,
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem('auth_token')
      // window.location.href = '/login' // Optional: Redirect to login
    }
    return Promise.reject(error)
  }
)

export const api = {
  health: {
    check: () => axiosInstance.get('/health'),
    analyze: (data) => axiosInstance.post('/analyze/food', data),
    analyzeImage: (formData) => axiosInstance.post('/analyze/image', formData, {
        headers: { 'Content-Type': 'multipart/form-data' }
    }),
    chat: (data) => axiosInstance.post('/chat', data),
    mealPlan: (data) => axiosInstance.post('/analyze/meal-plan', data),
  },
  recommendations: {
    get: (data) => axiosInstance.post('/recommendations', data),
    getTrending: (days = 30, topN = 10) => axiosInstance.get(`/trending?days=${days}&top_n=${topN}`),
    getSimilar: (itemId, topN = 5) => axiosInstance.get(`/similar/${itemId}?top_n=${topN}`),
  },
  items: {
    list: (params) => axiosInstance.get('/items', { params }),
    get: (id) => axiosInstance.get(`/items/${id}`),
    search: (query) => axiosInstance.get(`/items?q=${query}`), // Assuming search is via query param or filter
  },
  users: {
    get: (id) => axiosInstance.get(`/users/${id}`),
    list: (params) => axiosInstance.get('/users', { params }),
  },
  interactions: {
    create: (data) => axiosInstance.post('/interactions', data),
  }
}

export default axiosInstance
