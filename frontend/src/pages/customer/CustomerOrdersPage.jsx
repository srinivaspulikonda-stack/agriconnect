import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { Package, Clock, XCircle, Star } from 'lucide-react'
import api, { getApiError } from '../../services/api'
import { useToast } from '../../context/ToastContext'
import LoadingSpinner from '../../components/LoadingSpinner'
import StatusBadge from '../../components/StatusBadge'

export default function CustomerOrdersPage() {
  const toast = useToast()
  const [orders, setOrders] = useState([])
  const [filter, setFilter] = useState('')
  const [loading, setLoading] = useState(true)

  const loadOrders = async (st = filter) => {
    setLoading(true)
    try {
      const params = st ? { status: st } : {}
      const { data } = await api.get('/orders/customer', { params })
      setOrders(data || [])
    } catch (err) {
      toast.error(getApiError(err))
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    loadOrders(filter)
  }, [filter])

  const handleCancel = async (order) => {
    const reason = window.prompt('Reason for cancelling this order (optional):')
    if (reason === null) return
    try {
      await api.patch(`/orders/${order.id}/status`, {
        status: 'cancelled',
        reason: reason || 'Cancelled by customer',
      })
      toast.success(`Order ${order.order_number} cancelled and stock restored.`)
      loadOrders(filter)
    } catch (err) {
      toast.error(getApiError(err))
    }
  }

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
        <div>
          <h2 className="font-display text-2xl font-bold text-slate-900">My Orders</h2>
          <p className="text-sm text-slate-600">Track delivery status, inspect order history, and review delivered produce.</p>
        </div>
        <select
          value={filter}
          onChange={(e) => setFilter(e.target.value)}
          className="px-3.5 py-2 rounded-xl border border-slate-300 text-sm bg-white"
        >
          <option value="">All Statuses</option>
          <option value="pending">Pending</option>
          <option value="accepted">Accepted</option>
          <option value="processing">Processing</option>
          <option value="shipped">Shipped</option>
          <option value="delivered">Delivered</option>
          <option value="rejected">Rejected</option>
          <option value="cancelled">Cancelled</option>
        </select>
      </div>

      {loading ? (
        <LoadingSpinner label="Loading your orders..." />
      ) : orders.length === 0 ? (
        <div className="agri-card p-12 text-center text-slate-500">
          <Package className="w-10 h-10 mx-auto mb-2 text-slate-300" />
          No orders found.
        </div>
      ) : (
        <div className="space-y-4">
          {orders.map((order) => (
            <div key={order.id} className="agri-card p-5 space-y-4">
              <div className="flex flex-wrap items-center justify-between gap-3 border-b border-slate-100 pb-3">
                <div>
                  <div className="flex items-center gap-2.5">
                    <span className="font-display font-bold text-slate-900">{order.order_number}</span>
                    <StatusBadge status={order.status} />
                  </div>
                  <p className="text-xs text-slate-500 mt-0.5">
                    Farmer: <strong>{order.farmer_name}</strong> ({order.farmer_location}) •{' '}
                    {new Date(order.created_at).toLocaleString()}
                  </p>
                </div>
                <p className="text-lg font-extrabold text-green-700">₹{Number(order.total_amount).toFixed(2)}</p>
              </div>

              <div className="space-y-1.5 text-sm">
                {order.items.map((item) => (
                  <div key={item.id} className="flex justify-between items-center py-1">
                    <span className="text-slate-700">
                      {item.product_name_snapshot} — {item.quantity} {item.quantity_unit_snapshot} × ₹
                      {item.unit_price_snapshot}
                    </span>
                    <span className="font-bold text-slate-900">₹{Number(item.line_total).toFixed(2)}</span>
                  </div>
                ))}
              </div>

              <div className="p-3 rounded-xl bg-slate-50 border border-slate-100">
                <p className="text-xs font-bold text-slate-700 mb-2 flex items-center gap-1">
                  <Clock className="w-3.5 h-3.5 text-green-700" />
                  Order Status History
                </p>
                <div className="flex flex-wrap gap-2">
                  {order.status_history.map((h) => (
                    <span
                      key={h.id}
                      className="text-[11px] bg-white border border-slate-200 px-2.5 py-1 rounded-lg text-slate-700"
                    >
                      <strong className="uppercase">{h.status}</strong> ({new Date(h.created_at).toLocaleDateString()})
                    </span>
                  ))}
                </div>
              </div>

              <div className="flex flex-wrap items-center gap-3">
                {['pending', 'accepted'].includes(order.status) && (
                  <button
                    type="button"
                    onClick={() => handleCancel(order)}
                    className="inline-flex items-center gap-1.5 px-4 py-2 rounded-xl bg-rose-50 border border-rose-200 text-rose-700 hover:bg-rose-100 text-xs font-bold"
                  >
                    <XCircle className="w-4 h-4" />
                    Cancel Order
                  </button>
                )}
                {order.status === 'delivered' && (
                  <Link
                    to="/customer/reviews"
                    className="inline-flex items-center gap-1.5 px-4 py-2 rounded-xl bg-green-700 hover:bg-green-800 text-white text-xs font-bold"
                  >
                    <Star className="w-4 h-4" />
                    Rate &amp; Review Produce
                  </Link>
                )}
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  )
}
