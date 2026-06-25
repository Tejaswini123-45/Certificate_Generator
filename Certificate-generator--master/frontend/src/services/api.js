import axios from 'axios'

const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL || 'http://localhost:8000/api',
  headers: {
    'Content-Type': 'application/json'
  }
})

// Request interceptor to add auth token
api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('token')
    if (token) {
      config.headers.Authorization = `Bearer ${token}`
    }
    return config
  },
  (error) => Promise.reject(error)
)

// Response interceptor for error handling
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem('token')
      window.location.href = '/admin/login'
    }
    return Promise.reject(error)
  }
)

// Auth APIs
export const authAPI = {
  register: (data) => api.post('/auth/register', data),
  login: (email, password) => {
    const params = new URLSearchParams()
    params.append('username', email)
    params.append('password', password)
    return api.post('/auth/login', params, {
      headers: { 'Content-Type': 'application/x-www-form-urlencoded' }
    })
  },
  getMe: () => api.get('/auth/me')
}

// Event APIs
export const eventAPI = {
  create: (data) => api.post('/events/', data),
  list: () => api.get('/events/'),
  get: (id) => api.get(`/events/${id}`),
  update: (id, data) => api.patch(`/events/${id}`, data),
  delete: (id) => api.delete(`/events/${id}`),
  uploadTemplate: (id, file) => {
    const formData = new FormData()
    formData.append('file', file)
    return api.post(`/events/${id}/template`, formData, {
      headers: { 'Content-Type': 'multipart/form-data' }
    })
  }
}

// Participant APIs
export const participantAPI = {
  add: (data) => api.post('/participants/', data),
  bulkAdd: (data) => api.post('/participants/bulk', data),
  uploadExcel: (eventId, file) => {
    const formData = new FormData()
    formData.append('file', file)
    return api.post(`/participants/upload-excel?event_id=${eventId}`, formData, {
      headers: { 'Content-Type': 'multipart/form-data' }
    })
  },
  list: (eventId) => api.get(`/participants/event/${eventId}`),
  resendEmail: (participantId) => api.post(`/participants/resend-email/${participantId}`)
}

// Certificate APIs
export const certificateAPI = {
  claim: (data) => api.post('/certificates/claim', data),
  verify: (token, displayName) => 
    api.post('/certificates/verify', { token, display_name: displayName }, {
      responseType: 'blob'
    }),
  checkStatus: (email, eventId) => 
    api.get(`/certificates/check-status/${email}/${eventId}`)
}

// AI Insights APIs
export const aiAPI = {
  getEventInsights: (eventId) => api.get(`/ai-insights/event/${eventId}`),
  getProcessingAnalysis: () => api.get('/ai-insights/processing-analysis'),
  getDashboardSummary: () => api.get('/ai-insights/dashboard-summary')
}

export default api
