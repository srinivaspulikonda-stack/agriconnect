import { useEffect, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { Bell, CheckCheck, Circle } from 'lucide-react'
import api, { getApiError } from '../../services/api'
import { useToast } from '../../context/ToastContext'
import LoadingSpinner from '../../components/LoadingSpinner'

export default function NotificationsPage() {
  const toast = useToast()
  const navigate = useNavigate()
  const [items, setItems] = useState([])
  const [unreadCount, setUnreadCount] = useState(0)
  const [loading, setLoading] = useState(true)

  const load = async () => {
    try {
      const { data } = await api.get('/notifications')
      setItems(data.items || [])
      setUnreadCount(data.unread_count || 0)
    } catch (err) {
      toast.error(getApiError(err))
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    load()
  }, [])

  const markRead = async (notif) => {
    if (!notif.is_read) {
      try {
        await api.patch(`/notifications/${notif.id}/read`)
        setItems((prev) =>
          prev.map((n) => (n.id === notif.id ? { ...n, is_read: true } : n))
        )
        setUnreadCount((c) => Math.max(0, c - 1))
      } catch {
        // ignore
      }
    }
    if (notif.link_url) {
      navigate(notif.link_url)
    }
  }

  const markAllRead = async () => {
    try {
      await api.patch('/notifications/read-all')
      setItems((prev) => prev.map((n) => ({ ...n, is_read: true })))
      setUnreadCount(0)
      toast.success('All notifications marked as read.')
    } catch (err) {
      toast.error(getApiError(err))
    }
  }

  if (loading) return <LoadingSpinner label="Loading notifications..." />

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
        <div>
          <h2 className="font-display text-2xl font-bold text-slate-900">Notifications</h2>
          <p className="text-sm text-slate-600">{unreadCount} unread notifications</p>
        </div>
        {unreadCount > 0 && (
          <button
            type="button"
            onClick={markAllRead}
            className="inline-flex items-center gap-2 px-4 py-2 rounded-xl bg-green-700 hover:bg-green-800 text-white text-sm font-semibold"
          >
            <CheckCheck className="w-4 h-4" />
            Mark All as Read
          </button>
        )}
      </div>

      {items.length === 0 ? (
        <div className="agri-card p-12 text-center text-slate-500">
          <Bell className="w-10 h-10 mx-auto mb-2 text-slate-300" />
          <p>No notifications yet.</p>
        </div>
      ) : (
        <div className="space-y-3">
          {items.map((n) => (
            <div
              key={n.id}
              onClick={() => markRead(n)}
              className={`agri-card p-4 cursor-pointer transition-colors hover:border-green-300 flex items-start justify-between gap-4 ${
                !n.is_read ? 'bg-green-50/60 border-green-200' : ''
              }`}
            >
              <div className="flex items-start gap-3">
                <div className="mt-1">
                  {!n.is_read ? (
                    <Circle className="w-3 h-3 fill-green-600 text-green-600" />
                  ) : (
                    <Circle className="w-3 h-3 text-slate-300" />
                  )}
                </div>
                <div>
                  <h3 className="font-semibold text-sm text-slate-900">{n.title}</h3>
                  <p className="text-sm text-slate-600 mt-0.5">{n.message}</p>
                  <p className="text-xs text-slate-400 mt-1.5">
                    {new Date(n.created_at).toLocaleString()}
                  </p>
                </div>
              </div>
              {!n.is_read && (
                <span className="text-xs font-bold text-green-700 shrink-0">Mark Read</span>
              )}
            </div>
          ))}
        </div>
      )}
    </div>
  )
}
