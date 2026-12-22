import { useEffect, useState } from 'react'
import { FileText, CheckCircle2, XCircle, MapPin } from 'lucide-react'
import api, { getApiError } from '../../services/api'
import { useToast } from '../../context/ToastContext'
import LoadingSpinner from '../../components/LoadingSpinner'
import StatusBadge from '../../components/StatusBadge'

export default function AdminVerificationsPage() {
  const toast = useToast()
  const [requests, setRequests] = useState([])
  const [statusFilter, setStatusFilter] = useState('pending')
  const [loading, setLoading] = useState(true)

  const load = async (st = statusFilter) => {
    setLoading(true)
    try {
      const params = st ? { status: st } : {}
      const { data } = await api.get('/admin/verifications', { params })
      setRequests(data || [])
    } catch (err) {
      toast.error(getApiError(err))
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    load(statusFilter)
  }, [statusFilter])

  const openDocument = async (verificationId, docType = 'aadhaar') => {
    try {
      const response = await api.get(`/verification/${verificationId}/document`, {
        params: { doc_type: docType },
        responseType: 'blob',
      })
      const url = URL.createObjectURL(response.data)
      window.open(url, '_blank', 'noopener,noreferrer')
    } catch (err) {
      toast.error(getApiError(err, 'Unable to view document.'))
    }
  }

  const handleDecision = async (verificationId, action) => {
    let rejection_reason = null
    if (action === 'reject') {
      rejection_reason = window.prompt('Enter rejection reason (visible to the farmer):')
      if (!rejection_reason || !rejection_reason.trim()) return
    }
    try {
      await api.patch(`/admin/verifications/${verificationId}/decision`, {
        action,
        rejection_reason,
      })
      toast.success(`Verification ${action === 'approve' ? 'approved' : 'rejected'}.`)
      load(statusFilter)
    } catch (err) {
      toast.error(getApiError(err))
    }
  }

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
        <div>
          <h2 className="font-display text-2xl font-bold text-slate-900">Verification Requests</h2>
          <p className="text-sm text-slate-600">Inspect farmer identity documents and approve or reject applications.</p>
        </div>
        <select
          value={statusFilter}
          onChange={(e) => setStatusFilter(e.target.value)}
          className="px-3.5 py-2 rounded-xl border border-slate-300 text-sm bg-white"
        >
          <option value="pending">Pending Review</option>
          <option value="approved">Approved</option>
          <option value="rejected">Rejected</option>
          <option value="">All Requests</option>
        </select>
      </div>

      {loading ? (
        <LoadingSpinner label="Loading verification queue..." />
      ) : requests.length === 0 ? (
        <div className="agri-card p-12 text-center text-slate-500">No verification requests found.</div>
      ) : (
        <div className="space-y-4">
          {requests.map((v) => (
            <div key={v.id} className="agri-card p-5 space-y-4">
              <div className="flex flex-wrap items-start justify-between gap-3 border-b border-slate-100 pb-3">
                <div>
                  <div className="flex items-center gap-2.5">
                    <h3 className="font-display font-bold text-lg text-slate-900">{v.farmer_name}</h3>
                    <StatusBadge status={v.status} />
                  </div>
                  <p className="text-xs text-slate-500 mt-0.5">
                    Mobile: {v.mobile_number} • Submitted:{' '}
                    {v.submitted_at ? new Date(v.submitted_at).toLocaleString() : ''}
                  </p>
                </div>

                <div className="flex flex-wrap gap-2">
                  {v.has_identity_document && (
                    <button
                      type="button"
                      onClick={() => openDocument(v.id, 'aadhaar')}
                      className="inline-flex items-center gap-1.5 px-3.5 py-2 rounded-xl border border-green-700 text-green-800 hover:bg-green-50 text-xs font-bold"
                    >
                      <FileText className="w-4 h-4" />
                      Inspect Aadhaar
                    </button>
                  )}
                  {v.has_land_1b_document && (
                    <button
                      type="button"
                      onClick={() => openDocument(v.id, 'land_1b')}
                      className="inline-flex items-center gap-1.5 px-3.5 py-2 rounded-xl border border-emerald-700 text-emerald-800 hover:bg-emerald-50 text-xs font-bold"
                    >
                      <FileText className="w-4 h-4" />
                      Inspect 1B Land Record
                    </button>
                  )}
                </div>
              </div>

              <div className="grid grid-cols-1 sm:grid-cols-3 gap-3 text-sm">
                <div className="p-3 rounded-xl bg-slate-50">
                  <p className="text-xs text-slate-500">Location</p>
                  <p className="font-semibold text-slate-900 flex items-center gap-1">
                    <MapPin className="w-3.5 h-3.5 text-green-700" />
                    {v.village}, {v.district}
                  </p>
                  <p className="text-xs text-slate-600 mt-0.5">{v.farm_location}</p>
                </div>
                <div className="p-3 rounded-xl bg-slate-50">
                  <p className="text-xs text-slate-500">Farming Experience</p>
                  <p className="font-semibold text-slate-900">{v.farming_experience}</p>
                </div>
                <div className="p-3 rounded-xl bg-slate-50">
                  <p className="text-xs text-slate-500">Type of Farming</p>
                  <p className="font-semibold text-slate-900">{v.type_of_farming}</p>
                </div>
              </div>

              {v.farm_photo_urls?.length > 0 && (
                <div className="flex flex-wrap gap-2">
                  {v.farm_photo_urls.map((url, idx) => (
                    <a key={idx} href={url} target="_blank" rel="noreferrer">
                      <img src={url} alt="Farm" className="w-20 h-20 object-cover rounded-xl border" />
                    </a>
                  ))}
                </div>
              )}

              {v.rejection_reason && (
                <p className="text-xs text-red-700 bg-red-50 border border-red-200 p-2.5 rounded-xl">
                  <strong>Rejection Reason:</strong> {v.rejection_reason}
                </p>
              )}

              {v.status === 'pending' && (
                <div className="flex flex-wrap gap-3 pt-1">
                  <button
                    type="button"
                    onClick={() => handleDecision(v.id, 'approve')}
                    className="inline-flex items-center gap-1.5 px-5 py-2.5 rounded-xl bg-green-700 hover:bg-green-800 text-white text-xs font-bold"
                  >
                    <CheckCircle2 className="w-4 h-4" />
                    Approve Farmer
                  </button>
                  <button
                    type="button"
                    onClick={() => handleDecision(v.id, 'reject')}
                    className="inline-flex items-center gap-1.5 px-5 py-2.5 rounded-xl bg-red-50 border border-red-200 text-red-700 hover:bg-red-100 text-xs font-bold"
                  >
                    <XCircle className="w-4 h-4" />
                    Reject Request
                  </button>
                </div>
              )}
            </div>
          ))}
        </div>
      )}
    </div>
  )
}
