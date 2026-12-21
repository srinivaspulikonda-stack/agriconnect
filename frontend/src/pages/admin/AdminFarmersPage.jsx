import { useEffect, useState } from 'react'
import { Search, ShieldOff, ShieldCheck } from 'lucide-react'
import api, { getApiError } from '../../services/api'
import { useToast } from '../../context/ToastContext'
import LoadingSpinner from '../../components/LoadingSpinner'
import VerifiedBadge from '../../components/VerifiedBadge'

export default function AdminFarmersPage() {
  const toast = useToast()
  const [farmers, setFarmers] = useState([])
  const [search, setSearch] = useState('')
  const [loading, setLoading] = useState(true)

  const load = async (q = search) => {
    setLoading(true)
    try {
      const params = q.trim() ? { search: q.trim() } : {}
      const { data } = await api.get('/admin/farmers', { params })
      setFarmers(data || [])
    } catch (err) {
      toast.error(getApiError(err))
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    load('')
  }, [])

  const toggleSuspension = async (farmer) => {
    const suspend = !farmer.is_suspended
    const reason = suspend ? window.prompt(`Reason for suspending ${farmer.full_name}:`) : null
    if (suspend && reason === null) return
    try {
      await api.patch(`/admin/users/${farmer.id}/status`, { is_suspended: suspend, reason })
      toast.success(`Farmer account ${suspend ? 'suspended' : 'reactivated'}.`)
      load()
    } catch (err) {
      toast.error(getApiError(err))
    }
  }

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
        <div>
          <h2 className="font-display text-2xl font-bold text-slate-900">Farmer Management</h2>
          <p className="text-sm text-slate-600">Search registered farmers, inspect verification status, and manage accounts.</p>
        </div>
        <div className="flex gap-2">
          <div className="relative">
            <Search className="w-4 h-4 text-slate-400 absolute left-3 top-3" />
            <input
              type="text"
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              placeholder="Search farmers..."
              className="pl-9 pr-3 py-2 rounded-xl border border-slate-300 text-sm"
            />
          </div>
          <button
            type="button"
            onClick={() => load(search)}
            className="px-4 py-2 rounded-xl bg-green-700 text-white text-sm font-semibold"
          >
            Search
          </button>
        </div>
      </div>

      {loading ? (
        <LoadingSpinner label="Loading farmers..." />
      ) : (
        <div className="agri-card overflow-x-auto">
          <table className="w-full text-sm text-left">
            <thead className="bg-slate-50 border-b border-slate-200 text-xs uppercase text-slate-500">
              <tr>
                <th className="px-4 py-3">Farmer</th>
                <th className="px-4 py-3">Location</th>
                <th className="px-4 py-3">Verification</th>
                <th className="px-4 py-3">Account</th>
                <th className="px-4 py-3 text-right">Actions</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {farmers.map((f) => (
                <tr key={f.id}>
                  <td className="px-4 py-3">
                    <p className="font-bold text-slate-900">{f.full_name}</p>
                    <p className="text-xs text-slate-500">{f.email} • {f.mobile_number}</p>
                  </td>
                  <td className="px-4 py-3 text-xs text-slate-600">
                    {f.village}, {f.district}, {f.state}
                  </td>
                  <td className="px-4 py-3">
                    <VerifiedBadge isVerified={f.is_verified} status={f.verification_status} compact />
                  </td>
                  <td className="px-4 py-3">
                    <span className={`px-2 py-0.5 rounded-full text-xs font-bold ${
                      f.is_suspended ? 'bg-red-100 text-red-700' : 'bg-green-100 text-green-800'
                    }`}>
                      {f.is_suspended ? 'Suspended' : 'Active'}
                    </span>
                  </td>
                  <td className="px-4 py-3 text-right">
                    <button
                      type="button"
                      onClick={() => toggleSuspension(f)}
                      className={`inline-flex items-center gap-1 px-3 py-1.5 rounded-xl text-xs font-bold ${
                        f.is_suspended
                          ? 'bg-green-50 text-green-800 hover:bg-green-100'
                          : 'bg-red-50 text-red-700 hover:bg-red-100'
                      }`}
                    >
                      {f.is_suspended ? (
                        <>
                          <ShieldCheck className="w-3.5 h-3.5" /> Reactivate
                        </>
                      ) : (
                        <>
                          <ShieldOff className="w-3.5 h-3.5" /> Suspend
                        </>
                      )}
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  )
}
