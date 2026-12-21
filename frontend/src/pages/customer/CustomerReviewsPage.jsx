import { useEffect, useState } from 'react'
import { Star, Edit3, Trash2 } from 'lucide-react'
import api, { getApiError } from '../../services/api'
import { useToast } from '../../context/ToastContext'
import LoadingSpinner from '../../components/LoadingSpinner'

export default function CustomerReviewsPage() {
  const toast = useToast()
  const [eligible, setEligible] = useState([])
  const [myReviews, setMyReviews] = useState([])
  const [selectedItem, setSelectedItem] = useState(null)
  const [rating, setRating] = useState(5)
  const [description, setDescription] = useState('')
  const [editingId, setEditingId] = useState(null)
  const [loading, setLoading] = useState(true)

  const load = async () => {
    setLoading(true)
    try {
      const [eRes, mRes] = await Promise.all([api.get('/reviews/eligible'), api.get('/reviews/mine')])
      setEligible(eRes.data || [])
      setMyReviews(mRes.data || [])
    } catch (err) {
      toast.error(getApiError(err))
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    load()
  }, [])

  const handleSubmit = async (e) => {
    e.preventDefault()
    try {
      if (editingId) {
        await api.put(`/reviews/${editingId}`, { rating: Number(rating), description })
        toast.success('Review updated.')
      } else if (selectedItem) {
        await api.post('/reviews', {
          order_id: selectedItem.order_id,
          product_id: selectedItem.product_id,
          rating: Number(rating),
          description,
        })
        toast.success('Review submitted! Thank you for supporting verified farmers.')
      }
      setSelectedItem(null)
      setEditingId(null)
      setDescription('')
      setRating(5)
      load()
    } catch (err) {
      toast.error(getApiError(err))
    }
  }

  const handleDelete = async (id) => {
    if (!window.confirm('Delete this review?')) return
    try {
      await api.delete(`/reviews/${id}`)
      toast.success('Review deleted.')
      load()
    } catch (err) {
      toast.error(getApiError(err))
    }
  }

  if (loading) return <LoadingSpinner label="Loading your reviews..." />

  return (
    <div className="space-y-6">
      <div>
        <h2 className="font-display text-2xl font-bold text-slate-900">Ratings &amp; Reviews</h2>
        <p className="text-sm text-slate-600">Review farmers and fresh produce from your delivered orders.</p>
      </div>

      {eligible.length > 0 && (
        <div className="agri-card p-6 space-y-4">
          <h3 className="font-display font-bold text-lg text-slate-900">Ready to Review</h3>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
            {eligible.map((item) => (
              <div
                key={`${item.order_id}-${item.product_id}`}
                className="p-4 rounded-xl bg-green-50/60 border border-green-200 flex items-center justify-between gap-3"
              >
                <div>
                  <p className="font-bold text-sm text-slate-900">{item.product_name}</p>
                  <p className="text-xs text-slate-600">
                    {item.farmer_name} • Order {item.order_number}
                  </p>
                </div>
                <button
                  type="button"
                  onClick={() => {
                    setEditingId(null)
                    setSelectedItem(item)
                    setRating(5)
                    setDescription('')
                  }}
                  className="px-3.5 py-2 rounded-xl bg-green-700 hover:bg-green-800 text-white text-xs font-bold shrink-0"
                >
                  Write Review
                </button>
              </div>
            ))}
          </div>
        </div>
      )}

      {(selectedItem || editingId) && (
        <form onSubmit={handleSubmit} className="agri-card p-6 space-y-4 border-2 border-green-600">
          <h3 className="font-display font-bold text-lg">
            {editingId ? 'Edit Review' : `Reviewing: ${selectedItem?.product_name}`}
          </h3>
          <div>
            <label className="block text-sm font-semibold text-slate-700 mb-1">Rating (1–5 Stars)</label>
            <div className="flex items-center gap-2">
              {[1, 2, 3, 4, 5].map((num) => (
                <button
                  key={num}
                  type="button"
                  onClick={() => setRating(num)}
                  className={`p-2 rounded-lg border ${
                    rating >= num ? 'bg-amber-50 border-amber-300 text-amber-500' : 'border-slate-200 text-slate-300'
                  }`}
                >
                  <Star className={`w-5 h-5 ${rating >= num ? 'fill-amber-400' : ''}`} />
                </button>
              ))}
            </div>
          </div>
          <div>
            <label className="block text-sm font-semibold text-slate-700 mb-1">Your Review</label>
            <textarea
              rows={3}
              required
              minLength={5}
              value={description}
              onChange={(e) => setDescription(e.target.value)}
              placeholder="Share your feedback on produce quality, freshness, and farmer communication..."
              className="w-full px-3.5 py-2.5 rounded-xl border border-slate-300 text-sm"
            />
          </div>
          <div className="flex gap-2">
            <button
              type="submit"
              className="px-5 py-2 rounded-xl bg-green-700 hover:bg-green-800 text-white text-sm font-semibold"
            >
              {editingId ? 'Update Review' : 'Submit Review'}
            </button>
            <button
              type="button"
              onClick={() => {
                setSelectedItem(null)
                setEditingId(null)
              }}
              className="px-4 py-2 rounded-xl border border-slate-300 text-sm font-semibold"
            >
              Cancel
            </button>
          </div>
        </form>
      )}

      <div className="agri-card p-6 space-y-4">
        <h3 className="font-display font-bold text-lg text-slate-900">Submitted Reviews</h3>
        {myReviews.length === 0 ? (
          <p className="text-sm text-slate-500">You have not submitted any reviews yet.</p>
        ) : (
          <div className="space-y-3">
            {myReviews.map((rev) => (
              <div key={rev.id} className="p-4 rounded-xl bg-slate-50 border border-slate-100 flex items-start justify-between gap-4">
                <div>
                  <p className="font-bold text-sm text-slate-900">
                    {rev.product_name} <span className="text-xs font-normal text-slate-500">by {rev.farmer_name}</span>
                  </p>
                  <p className="text-xs font-bold text-amber-600 my-1">
                    {'★'.repeat(rev.rating)}{'☆'.repeat(5 - rev.rating)}
                  </p>
                  <p className="text-sm text-slate-700">{rev.description}</p>
                </div>
                <div className="flex gap-1">
                  <button
                    type="button"
                    onClick={() => {
                      setSelectedItem(null)
                      setEditingId(rev.id)
                      setRating(rev.rating)
                      setDescription(rev.description)
                    }}
                    className="p-1.5 rounded-lg text-slate-500 hover:text-green-700 hover:bg-green-50"
                  >
                    <Edit3 className="w-4 h-4" />
                  </button>
                  <button
                    type="button"
                    onClick={() => handleDelete(rev.id)}
                    className="p-1.5 rounded-lg text-slate-500 hover:text-red-700 hover:bg-red-50"
                  >
                    <Trash2 className="w-4 h-4" />
                  </button>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  )
}
