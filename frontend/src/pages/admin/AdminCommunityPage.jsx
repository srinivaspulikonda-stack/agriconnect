import { useEffect, useState } from 'react'
import { EyeOff, RotateCcw } from 'lucide-react'
import api, { getApiError } from '../../services/api'
import { useToast } from '../../context/ToastContext'
import LoadingSpinner from '../../components/LoadingSpinner'

export default function AdminCommunityPage() {
  const toast = useToast()
  const [posts, setPosts] = useState([])
  const [loading, setLoading] = useState(true)

  const load = async () => {
    setLoading(true)
    try {
      const { data } = await api.get('/admin/community/posts', { params: { include_inactive: true } })
      setPosts(data || [])
    } catch (err) {
      toast.error(getApiError(err))
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    load()
  }, [])

  const togglePost = async (post) => {
    try {
      await api.patch(`/admin/community/posts/${post.id}/toggle`, null, { params: { is_active: !post.is_active } })
      toast.success(`Post ${post.is_active ? 'hidden' : 'restored'}.`)
      load()
    } catch (err) {
      toast.error(getApiError(err))
    }
  }

  if (loading) return <LoadingSpinner label="Loading community posts..." />

  return (
    <div className="space-y-6">
      <div>
        <h2 className="font-display text-2xl font-bold text-slate-900">Community Management</h2>
        <p className="text-sm text-slate-600">Moderate knowledge-sharing posts across the farmer community.</p>
      </div>

      <div className="space-y-3">
        {posts.map((p) => (
          <div key={p.id} className="agri-card p-5 flex flex-col sm:flex-row sm:items-center justify-between gap-4">
            <div className="space-y-1">
              <div className="flex items-center gap-2">
                <span className="px-2.5 py-0.5 rounded-full bg-green-50 text-green-800 text-xs font-semibold">
                  {p.category_name}
                </span>
                <span className={`px-2 py-0.5 rounded-full text-xs font-bold ${
                  p.is_active ? 'bg-green-100 text-green-800' : 'bg-red-100 text-red-700'
                }`}>
                  {p.is_active ? 'Active' : 'Removed'}
                </span>
              </div>
              <h3 className="font-display font-bold text-slate-900">{p.title}</h3>
              <p className="text-xs text-slate-600 line-clamp-2">{p.description}</p>
              <p className="text-[11px] text-slate-400">
                By {p.author_name} • {p.likes_count} Likes • {p.comments_count} Replies
              </p>
            </div>
            <button
              type="button"
              onClick={() => togglePost(p)}
              className={`inline-flex items-center gap-1.5 px-4 py-2 rounded-xl text-xs font-bold shrink-0 ${
                p.is_active ? 'bg-red-50 text-red-700 hover:bg-red-100' : 'bg-green-50 text-green-800 hover:bg-green-100'
              }`}
            >
              {p.is_active ? <><EyeOff className="w-4 h-4" /> Remove Post</> : <><RotateCcw className="w-4 h-4" /> Restore Post</>}
            </button>
          </div>
        ))}
      </div>
    </div>
  )
}
