import { useEffect, useState } from 'react'
import { Flag, CheckCircle2, XCircle } from 'lucide-react'
import api, { getApiError } from '../../services/api'
import { useToast } from '../../context/ToastContext'
import LoadingSpinner from '../../components/LoadingSpinner'
import StatusBadge from '../../components/StatusBadge'

export default function AdminComplaintsPage() {
  const toast = useToast()
  const [reports, setReports] = useState([])
  const [statusFilter, setStatusFilter] = useState('pending')
  const [loading, setLoading] = useState(true)

  const load = async (st = statusFilter) => {
    setLoading(true)
    try {
      const params = st ? { status: st } : {}
      const { data } = await api.get('/admin/reports', { params })
      setReports(data || [])
    } catch (err) {
      toast.error(getApiError(err))
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    load(statusFilter)
  }, [statusFilter])

  const resolve = async (reportId, nextStatus, deactivateTarget) => {
    const notes = window.prompt('Resolution notes (optional):') || ''
    try {
      await api.patch(`/admin/reports/${reportId}`, {
        status: nextStatus,
        resolution_notes: notes,
        deactivate_target: deactivateTarget,
      })
      toast.success(`Report marked as ${nextStatus}.`)
      load(statusFilter)
    } catch (err) {
      toast.error(getApiError(err))
    }
  }

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
        <div>
          <h2 className="font-display text-2xl font-bold text-slate-900">Complaints &amp; Reported Content</h2>
          <p className="text-sm text-slate-600">Review reports submitted by farmers and customers.</p>
        </div>
        <select
          value={statusFilter}
          onChange={(e) => setStatusFilter(e.target.value)}
          className="px-3.5 py-2 rounded-xl border border-slate-300 text-sm bg-white"
        >
          <option value="pending">Pending</option>
          <option value="resolved">Resolved</option>
          <option value="dismissed">Dismissed</option>
          <option value="">All Reports</option>
        </select>
      </div>

      {loading ? (
        <LoadingSpinner label="Loading reports..." />
      ) : reports.length === 0 ? (
        <div className="agri-card p-12 text-center text-slate-500">
          <Flag className="w-10 h-10 mx-auto mb-2 text-slate-300" />
          No complaints in this view.
        </div>
      ) : (
        <div className="space-y-3">
          {reports.map((rep) => (
            <div key={rep.id} className="agri-card p-5 space-y-3">
              <div className="flex flex-wrap items-center justify-between gap-2">
                <div className="flex items-center gap-2">
                  <span className="px-2.5 py-0.5 rounded-full bg-slate-100 text-slate-700 text-xs font-bold uppercase">
                    {rep.target_type} #{rep.target_id}
                  </span>
                  <StatusBadge status={rep.status} />
                </div>
                <span className="text-xs text-slate-400">
                  Reported by {rep.reporter_name} • {new Date(rep.created_at).toLocaleString()}
                </span>
              </div>
              <p className="text-sm font-semibold text-slate-900">Reason: {rep.reason}</p>
              {rep.details && <p className="text-xs text-slate-600">{rep.details}</p>}

              {rep.status === 'pending' && (
                <div className="flex flex-wrap gap-2 pt-1">
                  <button
                    type="button"
                    onClick={() => resolve(rep.id, 'resolved', true)}
                    className="inline-flex items-center gap-1.5 px-4 py-2 rounded-xl bg-red-600 hover:bg-red-700 text-white text-xs font-bold"
                  >
                    <CheckCircle2 className="w-3.5 h-3.5" />
                    Remove Reported Content &amp; Resolve
                  </button>
                  <button
                    type="button"
                    onClick={() => resolve(rep.id, 'dismissed', false)}
                    className="inline-flex items-center gap-1.5 px-4 py-2 rounded-xl border border-slate-300 hover:bg-slate-50 text-slate-700 text-xs font-bold"
                  >
                    <XCircle className="w-3.5 h-3.5" />
                    Dismiss Report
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
