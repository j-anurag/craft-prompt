import axios from 'axios'

const api = axios.create({
  baseURL: '/api/v1',
  timeout: 120000,  // 2 min timeout — LLM calls can be slow
  headers: {
    'Content-Type': 'application/json',
  }
})

// Request interceptor — log outgoing requests
api.interceptors.request.use(
  (config) => {
    console.log(`[API] ${config.method?.toUpperCase()} ${config.url}`)
    return config
  },
  (error) => Promise.reject(error)
)

// Response interceptor — normalize errors
api.interceptors.response.use(
  (response) => response.data,
  (error) => {
    const message = error.response?.data?.detail
               || error.response?.data?.error
               || error.message
               || 'Something went wrong'
    return Promise.reject(new Error(message))
  }
)

// API functions — all return data directly (not response.data)

export const createSession = () =>
  api.post('/sessions')

export const uploadFiles = (files, sessionId = 'new') => {
  const formData = new FormData()
  formData.set('session_id', sessionId)
  files.forEach(file => formData.append('files', file))
  return api.post('/upload', formData, {
    headers: { 'Content-Type': 'multipart/form-data' }
  })
}

export const enhancePrompt = (sessionId, rawPrompt, userContext = null) =>
  api.post('/enhance', {
    session_id: sessionId,
    raw_prompt: rawPrompt,
    user_context: userContext
  })

export const getSession = (sessionId) =>
  api.get(`/session/${sessionId}`)

export const deleteSession = (sessionId) =>
  api.delete(`/session/${sessionId}`)

export const healthCheck = () =>
  api.get('/health')

export default api
