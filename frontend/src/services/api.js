import axios from 'axios'

const api = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || '/api/v1',
  timeout: 20000,
})

api.interceptors.request.use((config) => {
  const token = sessionStorage.getItem('sfc_token') || localStorage.getItem('sfc_token')
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      const url = error.config?.url || ''
      if (!url.includes('/auth/login')) {
        sessionStorage.removeItem('sfc_token')
        localStorage.removeItem('sfc_token')
        window.dispatchEvent(new CustomEvent('sfc:unauthorized'))
      }
    }
    return Promise.reject(error)
  }
)

export function getApiError(err, fallback = 'Something went wrong. Please try again.') {
  const detail = err?.response?.data?.detail
  if (typeof detail === 'string') return detail
  if (Array.isArray(detail) && detail.length > 0) {
    return detail.map((d) => d.msg || d.message || String(d)).join(', ')
  }
  return err?.message || fallback
}

export default api
