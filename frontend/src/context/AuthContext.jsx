import { createContext, useCallback, useContext, useEffect, useState } from 'react'
import api from '../services/api'
import { useLanguage } from './LanguageContext'

const AuthContext = createContext(null)

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null)
  const [loading, setLoading] = useState(true)
  const { setLang } = useLanguage()

  const persistToken = (token) => {
    localStorage.setItem('sfc_token', token)
  }

  const clearAuth = useCallback(() => {
    localStorage.removeItem('sfc_token')
    sessionStorage.removeItem('sfc_token')
    setUser(null)
  }, [])

  const fetchMe = useCallback(async () => {
    const token = localStorage.getItem('sfc_token') || sessionStorage.getItem('sfc_token')
    if (!token) {
      setUser(null)
      setLoading(false)
      return null
    }
    try {
      const { data } = await api.get('/auth/me')
      setUser(data)
      if (data?.preferred_language) {
        setLang(data.preferred_language, false)
      }
      return data
    } catch {
      clearAuth()
      return null
    } finally {
      setLoading(false)
    }
  }, [clearAuth, setLang])

  useEffect(() => {
    fetchMe()
    const handleUnauth = () => {
      clearAuth()
    }
    window.addEventListener('sfc:unauthorized', handleUnauth)
    return () => window.removeEventListener('sfc:unauthorized', handleUnauth)
  }, [fetchMe, clearAuth])

  const login = async (email, password) => {
    const { data } = await api.post('/auth/login', { email, password })
    persistToken(data.access_token)
    setUser(data.user)
    if (data.user?.preferred_language) {
      setLang(data.user.preferred_language, false)
    }
    return data.user
  }

  const registerFarmer = async (payload) => {
    const { data } = await api.post('/auth/register/farmer', payload)
    persistToken(data.access_token)
    setUser(data.user)
    return data.user
  }

  const registerCustomer = async (payload) => {
    const { data } = await api.post('/auth/register/customer', payload)
    persistToken(data.access_token)
    setUser(data.user)
    return data.user
  }

  const logout = async () => {
    try {
      await api.post('/auth/logout')
    } catch {
      // Clear local session even if token already expired
    } finally {
      clearAuth()
    }
  }

  const getDashboardRoute = (targetUser = user) => {
    if (!targetUser) return '/login'
    if (targetUser.role === 'farmer') return '/farmer'
    if (targetUser.role === 'customer') return '/customer'
    if (targetUser.role === 'admin') return '/admin'
    return '/'
  }

  return (
    <AuthContext.Provider
      value={{
        user,
        loading,
        isAuthenticated: Boolean(user),
        login,
        registerFarmer,
        registerCustomer,
        logout,
        refreshUser: fetchMe,
        getDashboardRoute,
      }}
    >
      {children}
    </AuthContext.Provider>
  )
}

export function useAuth() {
  const ctx = useContext(AuthContext)
  if (!ctx) throw new Error('useAuth must be used within AuthProvider')
  return ctx
}
