import { createContext, useContext, useState } from 'react'
import en from '../locales/en'
import te from '../locales/te'
import api from '../services/api'

const LanguageContext = createContext(null)
const TRANSLATIONS = { en, te }

export function LanguageProvider({ children }) {
  const [lang, setLang] = useState(() => localStorage.getItem('sfc_lang') || 'en')

  const changeLanguage = async (nextLang, syncBackend = true) => {
    if (!TRANSLATIONS[nextLang]) return
    setLang(nextLang)
    localStorage.setItem('sfc_lang', nextLang)
    if (syncBackend && (sessionStorage.getItem('sfc_token') || localStorage.getItem('sfc_token'))) {
      try {
        await api.patch('/auth/me/language', { preferred_language: nextLang })
      } catch {
        // Non-blocking preference sync
      }
    }
  }

  const t = TRANSLATIONS[lang] || en

  return (
    <LanguageContext.Provider value={{ lang, setLang: changeLanguage, t }}>
      {children}
    </LanguageContext.Provider>
  )
}

export function useLanguage() {
  const ctx = useContext(LanguageContext)
  if (!ctx) throw new Error('useLanguage must be used within LanguageProvider')
  return ctx
}
