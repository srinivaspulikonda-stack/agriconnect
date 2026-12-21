import { useEffect, useState } from 'react'
import { ShieldCheck, FileText, Upload, AlertCircle, CheckCircle2, Clock } from 'lucide-react'
import api, { getApiError } from '../../services/api'
import { useAuth } from '../../context/AuthContext'
import { useToast } from '../../context/ToastContext'
import LoadingSpinner from '../../components/LoadingSpinner'
import StatusBadge from '../../components/StatusBadge'

export default function FarmerVerificationPage() {
  const { refreshUser } = useAuth()
  const toast = useToast()

  const [verification, setVerification] = useState(null)
  const [loading, setLoading] = useState(true)
  const [submitting, setSubmitting] = useState(false)

  const [form, setForm] = useState({
    farmer_name: '',
    mobile_number: '',
    farm_location: '',
    village: '',
    district: '',
    farming_experience: '',
    type_of_farming: '',
  })
  const [identityDoc, setIdentityDoc] = useState(null)
  const [farmPhotos, setFarmPhotos] = useState([])

  const loadVerification = async () => {
    try {
      const { data } = await api.get('/verification/me')
      setVerification(data)
      setForm({
        farmer_name: data.farmer_name || '',
        mobile_number: data.mobile_number || '',
        farm_location: data.farm_location || '',
        village: data.village || '',
        district: data.district || '',
        farming_experience: data.farming_experience || '',
        type_of_farming: data.type_of_farming || '',
      })
    } catch (err) {
      toast.error(getApiError(err))
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    loadVerification()
  }, [])

  const handleViewOwnDocument = async () => {
    if (!verification?.id) return
    try {
      const response = await api.get(`/verification/${verification.id}/document`, {
        responseType: 'blob',
      })
      const blobUrl = URL.createObjectURL(response.data)
      window.open(blobUrl, '_blank', 'noopener,noreferrer')
    } catch (err) {
      toast.error(getApiError(err, 'Unable to open document.'))
    }
  }

  const handleSubmit = async (e) => {
    e.preventDefault()
    if (!verification?.has_identity_document && !identityDoc) {
      toast.error('Please upload your identity verification document (PDF, JPG, or PNG).')
      return
    }
    setSubmitting(true)
    try {
      const fd = new FormData()
      Object.entries(form).forEach(([k, v]) => fd.append(k, v))
      if (identityDoc) {
        fd.append('identity_document', identityDoc)
      }
      Array.from(farmPhotos).forEach((photo) => {
        fd.append('farm_photos', photo)
      })
      const { data } = await api.post('/verification/submit', fd)
      setVerification(data)
      setIdentityDoc(null)
      setFarmPhotos([])
      await refreshUser()
      toast.success('Verification request submitted for administrator review.')
    } catch (err) {
      toast.error(getApiError(err))
    } finally {
      setSubmitting(false)
    }
  }

  if (loading) return <LoadingSpinner label="Loading verification status..." />
  const status = verification?.status || 'not_submitted'
  const isApproved = status === 'approved'

  return (
    <div className="max-w-3xl space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
        <div>
          <h2 className="font-display text-2xl font-bold text-slate-900">Farmer Verification</h2>
          <p className="text-sm text-slate-600">
            Verify your identity and farm details to earn the Verified Farmer badge and list products.
          </p>
        </div>
        <StatusBadge status={status} />
      </div>

      {status === 'approved' && (
        <div className="p-5 rounded-2xl bg-green-50 border border-green-200 flex items-start gap-3">
          <CheckCircle2 className="w-6 h-6 text-green-700 shrink-0 mt-0.5" />
          <div>
            <h3 className="font-bold text-green-950">You Are a Verified Farmer!</h3>
            <p className="text-sm text-green-800 mt-0.5">
              Your verification was approved on{' '}
              {verification.reviewed_at ? new Date(verification.reviewed_at).toLocaleDateString() : 'file'}.
              You have full access to publish and manage agricultural products.
            </p>
          </div>
        </div>
      )}

      {status === 'pending' && (
        <div className="p-5 rounded-2xl bg-amber-50 border border-amber-200 flex items-start gap-3">
          <Clock className="w-6 h-6 text-amber-700 shrink-0 mt-0.5" />
          <div>
            <h3 className="font-bold text-amber-950">Pending Administrator Review</h3>
            <p className="text-sm text-amber-800 mt-0.5">
              Your documents were submitted on{' '}
              {verification.submitted_at ? new Date(verification.submitted_at).toLocaleString() : ''}.
              An administrator will review and update your status soon.
            </p>
          </div>
        </div>
      )}

      {status === 'rejected' && (
        <div className="p-5 rounded-2xl bg-red-50 border border-red-200 flex items-start gap-3">
          <AlertCircle className="w-6 h-6 text-red-700 shrink-0 mt-0.5" />
          <div>
            <h3 className="font-bold text-red-950">Verification Rejected — Please Correct &amp; Resubmit</h3>
            <p className="text-sm text-red-800 mt-1">
              <strong>Administrator Feedback:</strong> {verification.rejection_reason}
            </p>
          </div>
        </div>
      )}

      {verification?.has_identity_document && (
        <div className="agri-card p-4 flex items-center justify-between">
          <div className="flex items-center gap-3">
            <FileText className="w-5 h-5 text-green-700" />
            <div>
              <p className="text-sm font-semibold text-slate-900">Submitted Identity Document</p>
              <p className="text-xs text-slate-500">
                Stored securely (never publicly exposed). Visible only to you and administrators.
              </p>
            </div>
          </div>
          <button
            type="button"
            onClick={handleViewOwnDocument}
            className="px-4 py-2 rounded-xl border border-green-700 text-green-800 hover:bg-green-50 text-xs font-bold"
          >
            View Document
          </button>
        </div>
      )}

      {!isApproved && (
        <form onSubmit={handleSubmit} className="agri-card p-6 space-y-4">
          <h3 className="font-display font-bold text-lg text-slate-900 flex items-center gap-2">
            <ShieldCheck className="w-5 h-5 text-green-700" />
            {status === 'rejected' ? 'Update & Resubmit Verification' : 'Verification Application'}
          </h3>

          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <div>
              <label className="block text-sm font-semibold text-slate-700 mb-1">Farmer Name</label>
              <input
                type="text"
                required
                value={form.farmer_name}
                onChange={(e) => setForm({ ...form, farmer_name: e.target.value })}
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
            <label className="block text-sm font-semibold text-slate-700 mb-1">Farm Location / Survey Address</label>
            <input
              type="text"
              required
              value={form.farm_location}
              onChange={(e) => setForm({ ...form, farm_location: e.target.value })}
              className="w-full px-3.5 py-2.5 rounded-xl border border-slate-300 text-sm"
            />
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <div>
              <label className="block text-sm font-semibold text-slate-700 mb-1">Farming Experience</label>
              <input
                type="text"
                required
                value={form.farming_experience}
                onChange={(e) => setForm({ ...form, farming_experience: e.target.value })}
                placeholder="e.g. 10 years"
                className="w-full px-3.5 py-2.5 rounded-xl border border-slate-300 text-sm"
              />
            </div>
            <div>
              <label className="block text-sm font-semibold text-slate-700 mb-1">Type of Farming</label>
              <input
                type="text"
                required
                value={form.type_of_farming}
                onChange={(e) => setForm({ ...form, type_of_farming: e.target.value })}
                placeholder="e.g. Organic Vegetables & Millets"
                className="w-full px-3.5 py-2.5 rounded-xl border border-slate-300 text-sm"
              />
            </div>
          </div>

          <div>
            <label className="block text-sm font-semibold text-slate-700 mb-1">
              Identity Verification Document (PDF, JPG, PNG — Max 10MB)
            </label>
            <input
              type="file"
              accept=".pdf,image/png,image/jpeg,image/webp"
              onChange={(e) => setIdentityDoc(e.target.files?.[0] || null)}
              className="block w-full text-sm text-slate-600 file:mr-4 file:py-2 file:px-4 file:rounded-xl file:border-0 file:text-sm file:font-semibold file:bg-green-50 file:text-green-800 hover:file:bg-green-100"
            />
            {verification?.has_identity_document && (
              <p className="text-xs text-slate-500 mt-1">
                Leave blank to keep your previously uploaded document, or choose a new file to replace it.
              </p>
            )}
          </div>

          <div>
            <label className="block text-sm font-semibold text-slate-700 mb-1">
              Optional Farm Photographs (up to 5 images)
            </label>
            <input
              type="file"
              multiple
              accept="image/png,image/jpeg,image/webp"
              onChange={(e) => setFarmPhotos(e.target.files || [])}
              className="block w-full text-sm text-slate-600 file:mr-4 file:py-2 file:px-4 file:rounded-xl file:border-0 file:text-sm file:font-semibold file:bg-slate-100 file:text-slate-700 hover:file:bg-slate-200"
            />
          </div>

          <button
            type="submit"
            disabled={submitting}
            className="inline-flex items-center gap-2 px-6 py-3 rounded-xl bg-green-700 hover:bg-green-800 disabled:opacity-60 text-white text-sm font-semibold shadow-sm"
          >
            <Upload className="w-4 h-4" />
            {submitting ? 'Submitting...' : 'Submit Verification Request'}
          </button>
        </form>
      )}
    </div>
  )
}
