import { useState } from 'react'
import { Link, NavLink, useNavigate } from 'react-router-dom'
import {
  Sprout,
  Menu,
  X,
  ShoppingCart,
  Globe,
  LayoutDashboard,
  LogOut,
} from 'lucide-react'
import { useAuth } from '../context/AuthContext'
import { useCart } from '../context/CartContext'
import { useLanguage } from '../context/LanguageContext'

export default function Navbar() {
  const [open, setOpen] = useState(false)
  const { user, isAuthenticated, logout, getDashboardRoute } = useAuth()
  const { cart } = useCart()
  const { lang, setLang, t } = useLanguage()
  const navigate = useNavigate()

  const handleLogout = async () => {
    await logout()
    setOpen(false)
    navigate('/')
  }

  const navLinkClass = ({ isActive }) =>
    `px-3 py-2 rounded-lg text-sm font-medium transition-colors ${
      isActive
        ? 'bg-green-50 text-green-800 font-semibold'
        : 'text-slate-700 hover:text-green-800 hover:bg-green-50/60'
    }`

  return (
    <header className="sticky top-0 z-40 bg-white/95 backdrop-blur border-b border-slate-200">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex items-center justify-between h-16">
          <Link to="/" className="flex items-center gap-2.5 group">
            <div className="w-10 h-10 rounded-xl bg-green-700 text-white flex items-center justify-center shadow-sm group-hover:bg-green-800 transition-colors">
              <Sprout className="w-6 h-6" />
            </div>
            <div>
              <span className="font-display font-bold text-lg text-slate-900 block leading-tight">
                {t.brand}
              </span>
              <span className="text-[11px] text-green-700 font-medium hidden sm:block">
                {t.tagline}
              </span>
            </div>
          </Link>

          <nav className="hidden lg:flex items-center gap-1">
            <NavLink to="/" end className={navLinkClass}>
              {t.nav.home}
            </NavLink>
            <NavLink to="/marketplace" className={navLinkClass}>
              {t.nav.marketplace}
            </NavLink>
            <NavLink to="/about" className={navLinkClass}>
              {t.nav.about}
            </NavLink>
            <NavLink to="/community" className={navLinkClass}>
              {t.nav.community}
            </NavLink>
            <NavLink to="/contact" className={navLinkClass}>
              {t.nav.contact}
            </NavLink>
          </nav>

          <div className="hidden lg:flex items-center gap-2.5">
            <div className="flex items-center gap-1.5 bg-slate-100 rounded-xl px-2.5 py-1.5 border border-slate-200">
              <Globe className="w-4 h-4 text-green-700" />
              <select
                value={lang}
                onChange={(e) => setLang(e.target.value)}
                aria-label={t.common.languageLabel}
                className="bg-transparent text-xs font-semibold text-slate-700 focus:outline-none cursor-pointer"
              >
                <option value="en">English</option>
                <option value="te">తెలుగు</option>
              </select>
            </div>

            {user?.role === 'customer' && (
              <Link
                to="/customer/cart"
                className="relative p-2 rounded-xl text-slate-700 hover:bg-green-50 hover:text-green-800 transition-colors"
                aria-label={t.nav.cart}
              >
                <ShoppingCart className="w-5 h-5" />
                {cart.total_items > 0 && (
                  <span className="absolute -top-0.5 -right-0.5 bg-green-700 text-white text-[10px] font-bold px-1.5 py-0.5 rounded-full">
                    {cart.total_items}
                  </span>
                )}
              </Link>
            )}

            {isAuthenticated ? (
              <>
                <Link
                  to={getDashboardRoute()}
                  className="inline-flex items-center gap-1.5 px-4 py-2 rounded-xl bg-green-700 hover:bg-green-800 text-white text-sm font-semibold transition-colors shadow-sm"
                >
                  <LayoutDashboard className="w-4 h-4" />
                  {t.nav.dashboard}
                </Link>
                <button
                  type="button"
                  onClick={handleLogout}
                  className="inline-flex items-center gap-1.5 px-3 py-2 rounded-xl border border-slate-200 text-slate-700 hover:bg-slate-100 text-sm font-medium transition-colors"
                >
                  <LogOut className="w-4 h-4" />
                  {t.nav.logout}
                </button>
              </>
            ) : (
              <>
                <Link
                  to="/login"
                  className="px-4 py-2 rounded-xl border border-green-700 text-green-800 hover:bg-green-50 text-sm font-semibold transition-colors"
                >
                  {t.nav.login}
                </Link>
                <Link
                  to="/register"
                  className="px-4 py-2 rounded-xl bg-green-700 hover:bg-green-800 text-white text-sm font-semibold transition-colors shadow-sm"
                >
                  {t.nav.register}
                </Link>
              </>
            )}
          </div>

          <div className="flex lg:hidden items-center gap-2">
            {user?.role === 'customer' && (
              <Link to="/customer/cart" className="relative p-2 text-slate-700">
                <ShoppingCart className="w-5 h-5" />
                {cart.total_items > 0 && (
                  <span className="absolute -top-0.5 -right-0.5 bg-green-700 text-white text-[10px] font-bold px-1.5 rounded-full">
                    {cart.total_items}
                  </span>
                )}
              </Link>
            )}
            <button
              type="button"
              onClick={() => setOpen(!open)}
              className="p-2 rounded-xl text-slate-700 hover:bg-slate-100"
              aria-label="Toggle menu"
            >
              {open ? <X className="w-6 h-6" /> : <Menu className="w-6 h-6" />}
            </button>
          </div>
        </div>
      </div>

      {open && (
        <div className="lg:hidden border-t border-slate-200 bg-white px-4 py-4 space-y-2">
          <div className="flex items-center justify-between pb-2 mb-2 border-b border-slate-100">
            <span className="text-xs font-semibold text-slate-500">{t.common.languageLabel}</span>
            <select
              value={lang}
              onChange={(e) => setLang(e.target.value)}
              className="bg-slate-100 border border-slate-200 rounded-lg px-2.5 py-1 text-xs font-semibold"
            >
              <option value="en">English</option>
              <option value="te">తెలుగు</option>
            </select>
          </div>
          <NavLink to="/" end className={navLinkClass} onClick={() => setOpen(false)}>
            <span className="block">{t.nav.home}</span>
          </NavLink>
          <NavLink to="/marketplace" className={navLinkClass} onClick={() => setOpen(false)}>
            <span className="block">{t.nav.marketplace}</span>
          </NavLink>
          <NavLink to="/about" className={navLinkClass} onClick={() => setOpen(false)}>
            <span className="block">{t.nav.about}</span>
          </NavLink>
          <NavLink to="/community" className={navLinkClass} onClick={() => setOpen(false)}>
            <span className="block">{t.nav.community}</span>
          </NavLink>
          <NavLink to="/contact" className={navLinkClass} onClick={() => setOpen(false)}>
            <span className="block">{t.nav.contact}</span>
          </NavLink>

          <div className="pt-3 border-t border-slate-100 flex flex-col gap-2">
            {isAuthenticated ? (
              <>
                <Link
                  to={getDashboardRoute()}
                  onClick={() => setOpen(false)}
                  className="w-full text-center py-2.5 rounded-xl bg-green-700 text-white text-sm font-semibold"
                >
                  {t.nav.dashboard}
                </Link>
                <button
                  type="button"
                  onClick={handleLogout}
                  className="w-full text-center py-2.5 rounded-xl border border-slate-200 text-slate-700 text-sm font-semibold"
                >
                  {t.nav.logout}
                </button>
              </>
            ) : (
              <div className="grid grid-cols-2 gap-2">
                <Link
                  to="/login"
                  onClick={() => setOpen(false)}
                  className="text-center py-2.5 rounded-xl border border-green-700 text-green-800 text-sm font-semibold"
                >
                  {t.nav.login}
                </Link>
                <Link
                  to="/register"
                  onClick={() => setOpen(false)}
                  className="text-center py-2.5 rounded-xl bg-green-700 text-white text-sm font-semibold"
                >
                  {t.nav.register}
                </Link>
              </div>
            )}
          </div>
        </div>
      )}
    </header>
  )
}
