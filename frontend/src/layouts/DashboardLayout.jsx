import { useEffect, useState } from 'react'
import { Link, NavLink, Outlet, useNavigate } from 'react-router-dom'
import { Sprout, Menu, X, LogOut, Globe, Bell, ArrowLeft } from 'lucide-react'
import { useAuth } from '../context/AuthContext'
import { useLanguage } from '../context/LanguageContext'
import api from '../services/api'
import VerifiedBadge from '../components/VerifiedBadge'

export default function DashboardLayout({ title, navItems, notificationRoute }) {
  const [sidebarOpen, setSidebarOpen] = useState(false)
  const [unreadNotifs, setUnreadNotifs] = useState(0)
  const [unreadMsgs, setUnreadMsgs] = useState(0)
  const { user, logout } = useAuth()
  const { lang, setLang, t } = useLanguage()
  const navigate = useNavigate()

  useEffect(() => {
    let active = true
    const loadCounts = async () => {
      try {
        const [nRes, mRes] = await Promise.all([
          api.get('/notifications?unread_only=true&limit=1'),
          api.get('/messages/unread-count'),
        ])
        if (active) {
          setUnreadNotifs(nRes.data.unread_count || 0)
          setUnreadMsgs(mRes.data.unread_count || 0)
        }
      } catch {
        // Ignore polling errors
      }
    }
    loadCounts()
    const timer = setInterval(loadCounts, 15000)
    return () => {
      active = false
      clearInterval(timer)
    }
  }, [])

  const handleLogout = async () => {
    await logout()
    navigate('/login')
  }

  const linkClass = ({ isActive }) =>
    `flex items-center justify-between gap-2.5 px-3.5 py-2.5 rounded-xl text-sm font-medium transition-colors ${
      isActive
        ? 'bg-green-700 text-white shadow-sm'
        : 'text-slate-700 hover:bg-green-50 hover:text-green-800'
    }`

  const SidebarContent = () => (
    <div className="flex flex-col h-full">
      <div className="p-5 border-b border-slate-200">
        <Link to="/" className="flex items-center gap-2.5">
          <div className="w-9 h-9 rounded-xl bg-green-700 text-white flex items-center justify-center">
            <Sprout className="w-5 h-5" />
          </div>
          <div>
            <span className="font-display font-bold text-base text-slate-900 block leading-tight">
              {t.brand}
            </span>
            <span className="text-[11px] font-semibold text-green-700 uppercase tracking-wider">
              {title}
            </span>
          </div>
        </Link>
        {user && (
          <div className="mt-4 p-3 rounded-xl bg-green-50/70 border border-green-100">
            <p className="text-sm font-semibold text-slate-900 truncate">{user.full_name}</p>
            <p className="text-xs text-slate-500 truncate mb-2">{user.email}</p>
            {user.role === 'farmer' && (
              <VerifiedBadge isVerified={user.is_verified_farmer} status={user.verification_status} compact />
            )}
          </div>
        )}
      </div>

      <nav className="flex-1 overflow-y-auto p-3 space-y-1">
        {navItems.map((item) => {
          const Icon = item.icon
          const badge =
            item.badgeType === 'notifications'
              ? unreadNotifs
              : item.badgeType === 'messages'
                ? unreadMsgs
                : 0
          return (
            <NavLink
              key={item.to}
              to={item.to}
              end={item.end}
              className={linkClass}
              onClick={() => setSidebarOpen(false)}
            >
              <span className="flex items-center gap-2.5 min-w-0">
                <Icon className="w-4 h-4 shrink-0" />
                <span className="truncate">{item.label}</span>
              </span>
              {badge > 0 && (
                <span className="px-2 py-0.5 text-[11px] font-bold rounded-full bg-amber-400 text-slate-900">
                  {badge}
                </span>
              )}
            </NavLink>
          )
        })}
      </nav>

      <div className="p-3 border-t border-slate-200 space-y-1.5">
        <Link
          to="/"
          className="flex items-center gap-2.5 px-3.5 py-2.5 rounded-xl text-sm font-medium text-slate-600 hover:bg-slate-100"
        >
          <ArrowLeft className="w-4 h-4" />
          <span>Public Homepage</span>
        </Link>
        <button
          type="button"
          onClick={handleLogout}
          className="w-full flex items-center gap-2.5 px-3.5 py-2.5 rounded-xl text-sm font-semibold text-red-700 hover:bg-red-50 transition-colors"
        >
          <LogOut className="w-4 h-4" />
          <span>{t.nav.logout}</span>
        </button>
      </div>
    </div>
  )

  return (
    <div className="min-h-screen flex bg-[#F8FAF7]">
      <aside className="hidden lg:block w-68 shrink-0 bg-white border-r border-slate-200 sticky top-0 h-screen">
        <SidebarContent />
      </aside>

      {sidebarOpen && (
        <div className="fixed inset-0 z-50 lg:hidden flex">
          <div className="fixed inset-0 bg-slate-900/40" onClick={() => setSidebarOpen(false)} />
          <aside className="relative w-72 max-w-[85vw] bg-white h-full shadow-xl z-10">
            <button
              type="button"
              onClick={() => setSidebarOpen(false)}
              className="absolute top-4 right-4 p-1.5 rounded-lg text-slate-500 hover:bg-slate-100"
              aria-label="Close sidebar"
            >
              <X className="w-5 h-5" />
            </button>
            <SidebarContent />
          </aside>
        </div>
      )}

      <div className="flex-1 flex flex-col min-w-0">
        <header className="sticky top-0 z-30 bg-white/95 backdrop-blur border-b border-slate-200 px-4 sm:px-6 h-16 flex items-center justify-between">
          <div className="flex items-center gap-3">
            <button
              type="button"
              onClick={() => setSidebarOpen(true)}
              className="lg:hidden p-2 rounded-xl text-slate-700 hover:bg-slate-100"
              aria-label="Open menu"
            >
              <Menu className="w-5 h-5" />
            </button>
            <h1 className="font-display font-bold text-lg text-slate-900">{title}</h1>
          </div>

          <div className="flex items-center gap-3">
            <div className="flex items-center gap-1.5 bg-slate-100 rounded-xl px-2.5 py-1.5 border border-slate-200">
              <Globe className="w-4 h-4 text-green-700" />
              <select
                value={lang}
                onChange={(e) => setLang(e.target.value)}
                className="bg-transparent text-xs font-semibold text-slate-700 focus:outline-none cursor-pointer"
              >
                <option value="en">English</option>
                <option value="te">తెలుగు</option>
              </select>
            </div>
            {notificationRoute && (
              <Link
                to={notificationRoute}
                className="relative p-2 rounded-xl text-slate-700 hover:bg-green-50 hover:text-green-800"
                aria-label="Notifications"
              >
                <Bell className="w-5 h-5" />
                {unreadNotifs > 0 && (
                  <span className="absolute -top-0.5 -right-0.5 bg-red-600 text-white text-[10px] font-bold px-1.5 py-0.5 rounded-full">
                    {unreadNotifs}
                  </span>
                )}
              </Link>
            )}
          </div>
        </header>

        <main className="flex-1 p-4 sm:p-6 lg:p-8 max-w-7xl w-full mx-auto">
          <Outlet />
        </main>
      </div>
    </div>
  )
}
