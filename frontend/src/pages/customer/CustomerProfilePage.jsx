import { useEffect, useState } from 'react'
import { Camera, Save } from 'lucide-react'
import api, { getApiError } from '../../services/api'
import { useAuth } from '../../context/AuthContext'
import { useToast } from '../../context/ToastContext'
import LoadingSpinner from '../../components/LoadingSpinner'

export default function CustomerProfilePage() {
  const { refreshUser } = useAuth()
  const toast = useToast()

  const [profile, setProfile] = useState(null)
  const [form, setForm] = useState({ full_name: '', mobile_number: '', state: '', district: '', address: '' })
  const [loading, setLoading] = useState(true)
  const [saving, setSaving] = useState(false)

  useEffect(() => {
    api
      .get('/customers/me/profile')
      .then((res) => {
        setProfile(res.data)
        setForm({
          full_name: res.data.full_name || '',
          mobile_number: res.data.mobile_number || '',
          state: res.data.state || '',
          district: res.data.district || '',
          address: res.data.address || '',
        })
      })
      .catch((err) => toast.error(getApiError(err)))
      .finally(() => setLoading(false))
  }, [])

  const handleSave = async (e) => {
    e.preventDefault()
    setSaving(true)
    try {
      const { data } = await api.put('/customers/me/profile', form)
      setProfile(data)
      await refreshUser()
      toast.success('Profile updated.')
    } catch (err) {
      toast.error(getApiError(err))
    } finally {
      setSaving(false)
    }
  }

  const handlePhotoUpload = async (e) => {
    const file = e.target.files?.[0]
    if (!file) return
    try {
      const fd = new FormData()
      fd.append('file', file)
      const { data } = await api.post('/customers/me/profile/photo', fd)
      setProfile(data)
      await refreshUser()
      toast.success('Profile photo updated.')
    } catch (err) {
      toast.error(getApiError(err))
    }
  }

  if (loading) return <LoadingSpinner label="Loading profile..." />
  if (!profile) return null

  return (
    <div className="max-w-3xl space-y-6">
      <div className="agri-card p-6 flex items-center gap-4">
        <div className="relative">
          {profile.profile_image_url ? (
            <img src={profile.profile_image_url} alt={profile.full_name} className="w-16 h-16 rounded-full object-cover border-2 border-green-600" />
          ) : (
            <div className="w-16 h-16 rounded-full bg-green-100 text-green-800 font-bold text-xl flex items-center justify-center">
              {profile.full_name.charAt(0)}
            </div>
          )}
          <label className="absolute bottom-0 right-0 p-1.5 rounded-full bg-green-700 text-white cursor-pointer hover:bg-green-800">
            <Camera className="w-3.5 h-3.5" />
            <input type="file" accept="image/*" onChange={handlePhotoUpload} className="hidden" />
          </label>
        </div>
        <div>
          <h2 className="font-display text-xl font-bold text-slate-900">{profile.full_name}</h2>
          <p className="text-sm text-slate-500">{profile.email}</p>
        </div>
      </div>

      <form onSubmit={handleSave} className="agri-card p-6 space-y-4">
        <h3 className="font-display font-bold text-lg">Delivery &amp; Contact Information</h3>
        <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
          <div>
            <label className="block text-sm font-semibold text-slate-700 mb-1">Full Name</label>
            <input
              type="text"
              required
              value={form.full_name}
              onChange={(e) => setForm({ ...form, full_name: e.target.value })}
              className="w-full px-3.5 py-2.5 rounded-xl border border-slate-300 text-sm"
            />
          </div>
          <div>
            <label className="block text-sm font-semibold text-slate-700 mb-1">Mobile Number</label>
            <input
              type="tel"
              required
              value={form.mobile_number}
              onChange={(e) => setForm({ ...form, mobile_number: e.target.value })}
              className="w-full px-3.5 py-2.5 rounded-xl border border-slate-300 text-sm"
            />
          </div>
          <div>
            <label className="block text-sm font-semibold text-slate-700 mb-1">State</label>
            <input
              type="text"
              required
              value={form.state}
              onChange={(e) => setForm({ ...form, state: e.target.value })}
              className="w-full px-3.5 py-2.5 rounded-xl border border-slate-300 text-sm"
            />
          </div>
          <div>
            <label className="block text-sm font-semibold text-slate-700 mb-1">District</label>
            <input
              type="text"
              required
              value={form.district}
              onChange={(e) => setForm({ ...form, district: e.target.value })}
              className="w-full px-3.5 py-2.5 rounded-xl border border-slate-300 text-sm"
            />
          </div>
        </div>
        <div>
          <label className="block text-sm font-semibold text-slate-700 mb-1">Address</label>
          <textarea
            rows={2}
            required
            value={form.address}
            onChange={(e) => setForm({ ...form, address: e.target.value })}
            className="w-full px-3.5 py-2.5 rounded-xl border border-slate-300 text-sm"
          />
        </div>
        <button
          type="submit"
          disabled={saving}
          className="inline-flex items-center gap-2 px-5 py-2.5 rounded-xl bg-green-700 hover:bg-green-800 text-white text-sm font-semibold"
        >
          <Save className="w-4 h-4" />
          {saving ? 'Saving...' : 'Save Changes'}
        </button>
      </form>
    </div>
  )
}
