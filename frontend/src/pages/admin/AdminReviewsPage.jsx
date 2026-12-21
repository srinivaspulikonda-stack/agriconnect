import { useEffect, useState } from 'react'
import { EyeOff, RotateCcw } from 'lucide-react'
import api, { getApiError } from '../../services/api'
import { useToast } from '../../context/ToastContext'
import LoadingSpinner from '../../components/LoadingSpinner'

export default function AdminReviewsPage() {
  const toast = useToast()
  const [reviews, setReviews] = useState([])
  const [loading, setLoading] = useState(true)

  const load = async () => {
    setLoading(true)
    try {
      const { data } = await api.get('/admin/reviews')
      setReviews(data || [])
    } catch (err) {
      toast.error(getApiError(err))
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    load()
  }, [])

  const toggleReview = async (rev) => {
    try {
      await api.patch(`/admin/reviews/${rev.id}/toggle`, null, { params: { is_active: !rev.is_active } })
      toast.success(`Review ${rev.is_active ? 'hidden' : 'restored'}.`)
      load()
    } catch (err) {
      toast.error(getApiError(err))
    }
  }

  if (loading) return <LoadingSpinner label="Loading reviews..." />

  return (
    <div className="space-y-6">
      <div>
        <h2 className="font-display text-2xl font-bold text-slate-900">Reviews Management</h2>
        <p className="text-sm text-slate-600">Moderate customer ratings and reviews across the marketplace.</p>
      </div>

      <div className="space-y-3">
        {reviews.length === 0 ? (
          <div className="agri-card p-10 text-center text-slate-500">No reviews submitted yet.</div>
        ) : (
          reviews.map((r) => (
            <div key={r.id} className="agri-card p-5 flex flex-col sm:flex-row sm:items-center justify-between gap-4">
              <div>
                <p className="font-bold text-sm text-slate-900">
                  {r.product_name} — <span className="text-amber-600">{'★'.repeat(r.rating)}</span>
                </p>
                <p className="text-xs text-slate-500">
                  By {r.customer_name} for farmer {r.farmer_name}
                </p>
                <p className="text-sm text-slate-700 mt-1">{r.description}</p>
              </div>
              <button
                type="button"
                onClick={() => toggleReview(r)}
                className={`inline-flex items-center gap-1.5 px-4 py-2 rounded-xl text-xs font-bold shrink-0 ${
                  r.is_active ? 'bg-red-50 text-red-700 hover:bg-red-100' : 'bg-green-50 text-green-800 hover:bg-green-100'
                }`}
              >
                {r.is_active ? <><EyeOff className="w-4 h-4" /> Remove</> : <><RotateCcw className="w-4 h-4" /> Restore</>}
              </button>
            </div>
          ))
        )}
      </div>
    </div>
  )
}
