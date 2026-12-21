import { useEffect, useState } from 'react'
import { Camera, Star, Save } from 'lucide-react'
import api, { getApiError } from '../../services/api'
import { useAuth } from '../../context/AuthContext'
import { useToast } from '../../context/ToastContext'
import VerifiedBadge from '../../components/VerifiedBadge'
import LoadingSpinner from '../../components/LoadingSpinner'

export default function FarmerProfilePage() {
  const { refreshUser } = useAuth()
  const toast = useToast()

  const [profile, setProfile] = useState(null)
  const [reviewsData, setReviewsData] = useState({ stats: { average_rating: 0, total_reviews: 0 }, reviews: [] })
  const [form, setForm] = useState({
    full_name: '',
    mobile_number: '',
    state: '',
    district: '',
    village: '',
    farm_address: '',
    bio: '',
  })
  const [loading, setLoading] = useState(true)
  const [saving, setSaving] = useState(false)
  const [uploading, setUploading] = useState(false)

  useEffect(() => {
    const load = async () => {
      try {
        const { data } = await api.get('/farmers/me/profile')
        setProfile(data)
        setForm({
          full_name: data.full_name || '',
          mobile_number: data.mobile_number || '',
          state: data.state || '',
          district: data.district || '',
          village: data.village || '',
          farm_address: data.farm_address || '',
          bio: data.bio || '',
        })
        const revRes = await api.get(`/reviews/farmer/${data.user_id}`)
        setReviewsData(revRes.data)
      } catch (err) {
        toast.error(getApiError(err))
      } finally {
        setLoading(false)
      }
    }
    load()
  }, [])

  const handleSave = async (e) => {
    e.preventDefault()
    setSaving(true)
    try {
      const { data } = await api.put('/farmers/me/profile', form)
      setProfile(data)
      await refreshUser()
      toast.success('Farmer profile updated successfully.')
    } catch (err) {
      toast.error(getApiError(err))
    } finally {
      setSaving(false)
    }
  }

  const handlePhotoUpload = async (e) => {
    const file = e.target.files?.[0]
    if (!file) return
    setUploading(true)
    try {
      const fd = new FormData()
      fd.append('file', file)
      const { data } = await api.post('/farmers/me/profile/photo', fd)
      setProfile(data)
      await refreshUser()
      toast.success('Profile photograph updated.')
    } catch (err) {
      toast.error(getApiError(err))
    } finally {
      setUploading(false)
    }
  }

  if (loading) return <LoadingSpinner label="Loading farmer profile..." />
  if (!profile) return null

  return (
    <div className="space-y-6">
      <div className="agri-card p-6 flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div className="flex items-center gap-4">
          <div className="relative">
            {profile.profile_image_url ? (
              <img
                src={profile.profile_image_url}
                alt={profile.full_name}
                className="w-20 h-20 rounded-full object-cover border-2 border-green-600"
              />
            ) : (
              <div className="w-20 h-20 rounded-full bg-green-100 text-green-800 font-bold text-2xl flex items-center justify-center">
                {profile.full_name.charAt(0)}
              </div>
            )}
            <label className="absolute bottom-0 right-0 p-1.5 rounded-full bg-green-700 text-white cursor-pointer hover:bg-green-800 shadow">
              <Camera className="w-4 h-4" />
              <input type="file" accept="image/*" onChange={handlePhotoUpload} className="hidden" />
            </label>
          </div>
          <div>
            <div className="flex flex-wrap items-center gap-2">
              <h2 className="font-display text-xl font-bold text-slate-900">{profile.full_name}</h2>
              <VerifiedBadge isVerified={profile.is_verified} status={profile.verification_status} />
            </div>
            <p className="text-sm text-slate-500 mt-0.5">{profile.email}</p>
            {uploading && <p className="text-xs text-green-700 mt-1">Uploading photo...</p>}
          </div>
        </div>

        <div className="bg-green-50 border border-green-100 rounded-xl px-4 py-3 text-center">
          <div className="inline-flex items-center gap-1 font-bold text-lg text-amber-600">
            <Star className="w-5 h-5 fill-amber-400 text-amber-500" />
            {Number(profile.average_rating || 0).toFixed(1)}
          </div>
          <p className="text-xs text-slate-600">{profile.total_reviews} Customer Reviews</p>
        </div>
      </div>

      <form onSubmit={handleSave} className="agri-card p-6 space-y-4">
        <h3 className="font-display font-bold text-lg text-slate-900">Edit Farm &amp; Contact Details</h3>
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
          <div>
            <label className="block text-sm font-semibold text-slate-700 mb-1">Village</label>
            <input
              type="text"
              required
              value={form.village}
              onChange={(e) => setForm({ ...form, village: e.target.value })}
              className="w-full px-3.5 py-2.5 rounded-xl border border-slate-300 text-sm"
            />
          </div>
        </div>
        <div>
          <label className="block text-sm font-semibold text-slate-700 mb-1">Farm Address</label>
          <textarea
            rows={2}
            required
            value={form.farm_address}
            onChange={(e) => setForm({ ...form, farm_address: e.target.value })}
            className="w-full px-3.5 py-2.5 rounded-xl border border-slate-300 text-sm"
          />
        </div>
        <div>
          <label className="block text-sm font-semibold text-slate-700 mb-1">About Your Farm (Bio)</label>
          <textarea
            rows={3}
            value={form.bio}
            onChange={(e) => setForm({ ...form, bio: e.target.value })}
            placeholder="Describe your farming practices, organic certifications, and specialties..."
            className="w-full px-3.5 py-2.5 rounded-xl border border-slate-300 text-sm"
          />
        </div>
        <button
          type="submit"
          disabled={saving}
          className="inline-flex items-center gap-2 px-5 py-2.5 rounded-xl bg-green-700 hover:bg-green-800 text-white text-sm font-semibold"
        >
          <Save className="w-4 h-4" />
          {saving ? 'Saving...' : 'Save Profile'}
        </button>
      </form>

      <div className="agri-card p-6 space-y-4">
        <h3 className="font-display font-bold text-lg text-slate-900">Customer Reviews</h3>
        {reviewsData.reviews.length === 0 ? (
          <p className="text-sm text-slate-500">No customer reviews yet.</p>
        ) : (
          <div className="space-y-3">
            {reviewsData.reviews.map((rev) => (
              <div key={rev.id} className="p-4 rounded-xl bg-slate-50 border border-slate-100">
                <div className="flex items-center justify-between mb-1">
                  <span className="font-semibold text-sm text-slate-900">
                    {rev.customer_name} • <span className="text-green-700">{rev.product_name}</span>
                  </span>
                  <span className="text-xs font-bold text-amber-600">
                    {'★'.repeat(rev.rating)}{'☆'.repeat(5 - rev.rating)}
                  </span>
                </div>
                <p className="text-sm text-slate-700">{rev.description}</p>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  )
}
