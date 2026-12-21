import { useState } from 'react'
import { Globe, Lock, ShieldCheck } from 'lucide-react'
import api, { getApiError } from '../../services/api'
import { useLanguage } from '../../context/LanguageContext'
import { useToast } from '../../context/ToastContext'

export default function SettingsPage() {
  const { lang, setLang } = useLanguage()
  const toast = useToast()
  const [form, setForm] = useState({
    current_password: '',
    new_password: '',
    confirm_password: '',
  })
  const [saving, setSaving] = useState(false)

  const handlePasswordChange = async (e) => {
    e.preventDefault()
    if (form.new_password !== form.confirm_password) {
      toast.error('New passwords do not match.')
      return
    }
    setSaving(true)
    try {
      const { data } = await api.post('/auth/change-password', form)
      localStorage.setItem('sfc_token', data.access_token)
      toast.success('Password updated successfully.')
      setForm({ current_password: '', new_password: '', confirm_password: '' })
    } catch (err) {
      toast.error(getApiError(err))
    } finally {
      setSaving(false)
    }
  }

  return (
    <div className="max-w-3xl space-y-6">
      <div>
        <h2 className="font-display text-2xl font-bold text-slate-900">Account Settings</h2>
        <p className="text-sm text-slate-600">Manage your language preference and password security.</p>
      </div>

      <div className="agri-card p-6 space-y-4">
        <div className="flex items-center gap-2 font-display font-bold text-lg text-slate-900">
          <Globe className="w-5 h-5 text-green-700" />
          Language Preference
        </div>
        <div className="flex flex-wrap gap-3">
          {[
            { code: 'en', label: 'English' },
            { code: 'te', label: 'తెలుగు (Telugu)' },
          ].map((opt) => (
            <button
              key={opt.code}
              type="button"
              onClick={() => {
                setLang(opt.code)
                toast.success(`Language changed to ${opt.label}`)
              }}
              className={`px-5 py-2.5 rounded-xl border-2 text-sm font-semibold transition-colors ${
                lang === opt.code
                  ? 'border-green-700 bg-green-50 text-green-800'
                  : 'border-slate-200 text-slate-700 hover:border-green-300'
              }`}
            >
              {opt.label}
            </button>
          ))}
        </div>
      </div>

      <div className="agri-card p-6 space-y-4">
        <div className="flex items-center gap-2 font-display font-bold text-lg text-slate-900">
          <Lock className="w-5 h-5 text-green-700" />
          Change Password
        </div>
        <form onSubmit={handlePasswordChange} className="space-y-4">
          <div>
            <label className="block text-sm font-semibold text-slate-700 mb-1">Current Password</label>
            <input
              type="password"
              required
              value={form.current_password}
              onChange={(e) => setForm({ ...form, current_password: e.target.value })}
              className="w-full px-3.5 py-2.5 rounded-xl border border-slate-300 text-sm"
            />
          </div>
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <div>
              <label className="block text-sm font-semibold text-slate-700 mb-1">New Password</label>
              <input
                type="password"
                required
                minLength={8}
                value={form.new_password}
                onChange={(e) => setForm({ ...form, new_password: e.target.value })}
                className="w-full px-3.5 py-2.5 rounded-xl border border-slate-300 text-sm"
                placeholder="Min 8 chars, Aa1"
              />
            </div>
            <div>
              <label className="block text-sm font-semibold text-slate-700 mb-1">Confirm New Password</label>
              <input
                type="password"
                required
                minLength={8}
                value={form.confirm_password}
                onChange={(e) => setForm({ ...form, confirm_password: e.target.value })}
                className="w-full px-3.5 py-2.5 rounded-xl border border-slate-300 text-sm"
              />
            </div>
          </div>
          <button
            type="submit"
            disabled={saving}
            className="inline-flex items-center gap-2 px-5 py-2.5 rounded-xl bg-green-700 hover:bg-green-800 text-white text-sm font-semibold"
          >
            <ShieldCheck className="w-4 h-4" />
            {saving ? 'Updating...' : 'Update Password'}
          </button>
        </form>
      </div>
    </div>
  )
}
