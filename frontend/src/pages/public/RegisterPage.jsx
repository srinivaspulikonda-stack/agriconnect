import { useState } from 'react'
import { Link, useNavigate, useSearchParams } from 'react-router-dom'
import { Sprout, ShoppingBag, UserPlus } from 'lucide-react'
import { useAuth } from '../../context/AuthContext'
import { useLanguage } from '../../context/LanguageContext'
import { useToast } from '../../context/ToastContext'
import { getApiError } from '../../services/api'

export default function RegisterPage() {
  const { t } = useLanguage()
  const { registerFarmer, registerCustomer, getDashboardRoute } = useAuth()
  const toast = useToast()
  const navigate = useNavigate()
  const [searchParams] = useSearchParams()

  const initialRole = searchParams.get('role') === 'farmer' ? 'farmer' : 'customer'
  const [role, setRole] = useState(initialRole)
  const [error, setError] = useState('')
  const [submitting, setSubmitting] = useState(false)

  const [form, setForm] = useState({
    full_name: '',
    email: '',
    mobile_number: '',
    password: '',
    confirm_password: '',
    state: '',
    district: '',
    village: '',
    farm_address: '',
    address: '',
  })

  const setField = (key, val) => setForm((prev) => ({ ...prev, [key]: val }))

  const handleSubmit = async (e) => {
    e.preventDefault()
    setError('')

    if (form.password !== form.confirm_password) {
      setError('Passwords do not match.')
      return
    }
    if (form.password.length < 8) {
      setError('Password must be at least 8 characters long.')
      return
    }

    setSubmitting(true)
    try {
      let user
      if (role === 'farmer') {
        user = await registerFarmer({
          full_name: form.full_name,
          email: form.email,
          mobile_number: form.mobile_number,
          password: form.password,
          confirm_password: form.confirm_password,
          state: form.state,
          district: form.district,
          village: form.village,
          farm_address: form.farm_address,
        })
      } else {
        user = await registerCustomer({
          full_name: form.full_name,
          email: form.email,
          mobile_number: form.mobile_number,
          password: form.password,
          confirm_password: form.confirm_password,
          state: form.state,
          district: form.district,
          address: form.address,
        })
      }
      toast.success('Registration successful! Welcome to Smart Farmer Connect.')
      navigate(getDashboardRoute(user), { replace: true })
    } catch (err) {
      const msg = getApiError(err, 'Registration failed. Please verify your details.')
      setError(msg)
      toast.error(msg)
    } finally {
      setSubmitting(false)
    }
  }

  return (
    <div className="max-w-2xl mx-auto px-4 py-10">
      <div className="agri-card p-6 sm:p-8">
        <div className="text-center mb-6">
          <h1 className="font-display text-2xl sm:text-3xl font-extrabold text-slate-900">
            {t.auth.registerTitle}
          </h1>
          <p className="text-sm text-slate-600 mt-1">{t.auth.registerSubtitle}</p>
        </div>

        {/* Role Selector */}
        <div className="grid grid-cols-2 gap-3 mb-6">
          <button
            type="button"
            onClick={() => setRole('farmer')}
            className={`flex items-center justify-center gap-2 py-3 px-4 rounded-xl border-2 text-sm font-bold transition-all ${
              role === 'farmer'
                ? 'border-green-700 bg-green-50 text-green-800 shadow-sm'
                : 'border-slate-200 text-slate-600 hover:border-green-300'
            }`}
          >
            <Sprout className="w-5 h-5" />
            {t.auth.asFarmer}
          </button>
          <button
            type="button"
            onClick={() => setRole('customer')}
            className={`flex items-center justify-center gap-2 py-3 px-4 rounded-xl border-2 text-sm font-bold transition-all ${
              role === 'customer'
                ? 'border-green-700 bg-green-50 text-green-800 shadow-sm'
                : 'border-slate-200 text-slate-600 hover:border-green-300'
            }`}
          >
            <ShoppingBag className="w-5 h-5" />
            {t.auth.asCustomer}
          </button>
        </div>

        {error && (
          <div className="mb-4 p-3 rounded-xl bg-red-50 border border-red-200 text-red-700 text-sm">
            {error}
          </div>
        )}

        <form onSubmit={handleSubmit} className="space-y-4">
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <div>
              <label className="block text-sm font-semibold text-slate-700 mb-1">{t.auth.fullName}</label>
              <input
                type="text"
                required
                minLength={2}
                value={form.full_name}
                onChange={(e) => setField('full_name', e.target.value)}
                className="w-full px-3.5 py-2.5 rounded-xl border border-slate-300 focus:ring-2 focus:ring-green-600 focus:outline-none text-sm"
                placeholder="Full name"
              />
            </div>
            <div>
              <label className="block text-sm font-semibold text-slate-700 mb-1">{t.auth.mobileNumber}</label>
              <input
                type="tel"
                required
                value={form.mobile_number}
                onChange={(e) => setField('mobile_number', e.target.value)}
                className="w-full px-3.5 py-2.5 rounded-xl border border-slate-300 focus:ring-2 focus:ring-green-600 focus:outline-none text-sm"
                placeholder="e.g. 9876543210"
              />
            </div>
          </div>

          <div>
            <label className="block text-sm font-semibold text-slate-700 mb-1">{t.auth.email}</label>
            <input
              type="email"
              required
              value={form.email}
              onChange={(e) => setField('email', e.target.value)}
              className="w-full px-3.5 py-2.5 rounded-xl border border-slate-300 focus:ring-2 focus:ring-green-600 focus:outline-none text-sm"
              placeholder="you@example.com"
            />
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <div>
              <label className="block text-sm font-semibold text-slate-700 mb-1">{t.auth.password}</label>
              <input
                type="password"
                required
                minLength={8}
                value={form.password}
                onChange={(e) => setField('password', e.target.value)}
                className="w-full px-3.5 py-2.5 rounded-xl border border-slate-300 focus:ring-2 focus:ring-green-600 focus:outline-none text-sm"
                placeholder="Min 8 chars, Aa1"
              />
            </div>
            <div>
              <label className="block text-sm font-semibold text-slate-700 mb-1">{t.auth.confirmPassword}</label>
              <input
                type="password"
                required
                minLength={8}
                value={form.confirm_password}
                onChange={(e) => setField('confirm_password', e.target.value)}
                className="w-full px-3.5 py-2.5 rounded-xl border border-slate-300 focus:ring-2 focus:ring-green-600 focus:outline-none text-sm"
                placeholder="Re-enter password"
              />
            </div>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <div>
              <label className="block text-sm font-semibold text-slate-700 mb-1">{t.auth.state}</label>
              <input
                type="text"
                required
                value={form.state}
                onChange={(e) => setField('state', e.target.value)}
                className="w-full px-3.5 py-2.5 rounded-xl border border-slate-300 focus:ring-2 focus:ring-green-600 focus:outline-none text-sm"
                placeholder="e.g. Andhra Pradesh"
              />
            </div>
            <div>
              <label className="block text-sm font-semibold text-slate-700 mb-1">{t.auth.district}</label>
              <input
                type="text"
                required
                value={form.district}
                onChange={(e) => setField('district', e.target.value)}
                className="w-full px-3.5 py-2.5 rounded-xl border border-slate-300 focus:ring-2 focus:ring-green-600 focus:outline-none text-sm"
                placeholder="e.g. Guntur"
              />
            </div>
          </div>

          {role === 'farmer' ? (
            <>
              <div>
                <label className="block text-sm font-semibold text-slate-700 mb-1">{t.auth.village}</label>
                <input
                  type="text"
                  required
                  value={form.village}
                  onChange={(e) => setField('village', e.target.value)}
                  className="w-full px-3.5 py-2.5 rounded-xl border border-slate-300 focus:ring-2 focus:ring-green-600 focus:outline-none text-sm"
                  placeholder="Village / Mandal"
                />
              </div>
              <div>
                <label className="block text-sm font-semibold text-slate-700 mb-1">{t.auth.farmAddress}</label>
                <textarea
                  rows={2}
                  required
                  minLength={5}
                  value={form.farm_address}
                  onChange={(e) => setField('farm_address', e.target.value)}
                  className="w-full px-3.5 py-2.5 rounded-xl border border-slate-300 focus:ring-2 focus:ring-green-600 focus:outline-none text-sm"
                  placeholder="Survey number, road, landmark"
                />
              </div>
            </>
          ) : (
            <div>
              <label className="block text-sm font-semibold text-slate-700 mb-1">{t.auth.address}</label>
              <textarea
                rows={2}
                required
                minLength={5}
                value={form.address}
                onChange={(e) => setField('address', e.target.value)}
                className="w-full px-3.5 py-2.5 rounded-xl border border-slate-300 focus:ring-2 focus:ring-green-600 focus:outline-none text-sm"
                placeholder="Door no, street, locality"
              />
            </div>
          )}

          <p className="text-xs text-slate-500">
            Password must be at least 8 characters and include an uppercase letter, lowercase letter, and number.
          </p>

          <button
            type="submit"
            disabled={submitting}
            className="w-full inline-flex items-center justify-center gap-2 py-3 px-4 rounded-xl bg-green-700 hover:bg-green-800 disabled:opacity-60 text-white font-semibold text-sm transition-colors shadow-sm"
          >
            <UserPlus className="w-4 h-4" />
            {submitting
              ? 'Creating Account...'
              : role === 'farmer'
                ? t.auth.asFarmer
                : t.auth.asCustomer}
          </button>
        </form>

        <p className="text-center text-sm text-slate-600 mt-6">
          {t.auth.haveAccount}{' '}
          <Link to="/login" className="font-bold text-green-700 hover:underline">
            {t.nav.login}
          </Link>
        </p>
      </div>
    </div>
  )
}
