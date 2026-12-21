import { useEffect, useState } from 'react'
import { Search, ShieldOff, ShieldCheck } from 'lucide-react'
import api, { getApiError } from '../../services/api'
import { useToast } from '../../context/ToastContext'
import LoadingSpinner from '../../components/LoadingSpinner'

export default function AdminCustomersPage() {
  const toast = useToast()
  const [customers, setCustomers] = useState([])
  const [search, setSearch] = useState('')
  const [loading, setLoading] = useState(true)

  const load = async (q = search) => {
    setLoading(true)
    try {
      const params = q.trim() ? { search: q.trim() } : {}
      const { data } = await api.get('/admin/customers', { params })
      setCustomers(data || [])
    } catch (err) {
      toast.error(getApiError(err))
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    load('')
  }, [])

  const toggleSuspension = async (cust) => {
    const suspend = !cust.is_suspended
    const reason = suspend ? window.prompt(`Reason for suspending ${cust.full_name}:`) : null
    if (suspend && reason === null) return
    try {
      await api.patch(`/admin/users/${cust.id}/status`, { is_suspended: suspend, reason })
      toast.success(`Customer account ${suspend ? 'suspended' : 'reactivated'}.`)
      load()
    } catch (err) {
      toast.error(getApiError(err))
    }
  }

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
        <div>
          <h2 className="font-display text-2xl font-bold text-slate-900">Customer Management</h2>
          <p className="text-sm text-slate-600">View registered buyers and manage account compliance.</p>
        </div>
        <div className="flex gap-2">
          <div className="relative">
            <Search className="w-4 h-4 text-slate-400 absolute left-3 top-3" />
            <input
              type="text"
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              placeholder="Search customers..."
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
        <LoadingSpinner label="Loading customers..." />
      ) : (
        <div className="agri-card overflow-x-auto">
          <table className="w-full text-sm text-left">
            <thead className="bg-slate-50 border-b border-slate-200 text-xs uppercase text-slate-500">
              <tr>
                <th className="px-4 py-3">Customer</th>
                <th className="px-4 py-3">Location</th>
                <th className="px-4 py-3">Status</th>
                <th className="px-4 py-3 text-right">Actions</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {customers.map((c) => (
                <tr key={c.id}>
                  <td className="px-4 py-3">
                    <p className="font-bold text-slate-900">{c.full_name}</p>
                    <p className="text-xs text-slate-500">{c.email} • {c.mobile_number}</p>
                  </td>
                  <td className="px-4 py-3 text-xs text-slate-600">
                    {c.address}, {c.district}, {c.state}
                  </td>
                  <td className="px-4 py-3">
                    <span className={`px-2 py-0.5 rounded-full text-xs font-bold ${
                      c.is_suspended ? 'bg-red-100 text-red-700' : 'bg-green-100 text-green-800'
                    }`}>
                      {c.is_suspended ? 'Suspended' : 'Active'}
                    </span>
                  </td>
                  <td className="px-4 py-3 text-right">
                    <button
                      type="button"
                      onClick={() => toggleSuspension(c)}
                      className={`inline-flex items-center gap-1 px-3 py-1.5 rounded-xl text-xs font-bold ${
                        c.is_suspended
                          ? 'bg-green-50 text-green-800 hover:bg-green-100'
                          : 'bg-red-50 text-red-700 hover:bg-red-100'
                      }`}
                    >
                      {c.is_suspended ? (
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
