import { useEffect, useState } from 'react'
import { PackageCheck, MapPin, Phone } from 'lucide-react'
import api, { getApiError } from '../../services/api'
import { useToast } from '../../context/ToastContext'
import LoadingSpinner from '../../components/LoadingSpinner'
import StatusBadge from '../../components/StatusBadge'

export default function FarmerOrdersPage() {
  const toast = useToast()
  const [orders, setOrders] = useState([])
  const [filter, setFilter] = useState('')
  const [loading, setLoading] = useState(true)

  const loadOrders = async (statusFilter = filter) => {
    setLoading(true)
    try {
      const params = statusFilter ? { status: statusFilter } : {}
      const { data } = await api.get('/orders/farmer', { params })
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

  const handleStatusChange = async (orderId, nextStatus) => {
    let reason = null
    if (nextStatus === 'rejected') {
      reason = window.prompt('Enter rejection reason for the customer:')
      if (!reason) return
    }
    try {
      await api.patch(`/orders/${orderId}/status`, {
        status: nextStatus,
        reason,
        notes: `Updated to ${nextStatus} by farmer`,
      })
      toast.success(`Order marked as ${nextStatus}.`)
      loadOrders(filter)
    } catch (err) {
      toast.error(getApiError(err))
    }
  }

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
        <div>
          <h2 className="font-display text-2xl font-bold text-slate-900">Manage Incoming Orders</h2>
          <p className="text-sm text-slate-600">Review customer orders, accept or reject, and update delivery status.</p>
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
        <LoadingSpinner label="Loading orders..." />
      ) : orders.length === 0 ? (
        <div className="agri-card p-12 text-center text-slate-500">
          <PackageCheck className="w-10 h-10 mx-auto mb-2 text-slate-300" />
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
                    Placed on {new Date(order.created_at).toLocaleString()} • Payment: {order.payment_method.toUpperCase()}
                  </p>
                </div>
                <p className="text-lg font-extrabold text-green-700">₹{Number(order.total_amount).toFixed(2)}</p>
              </div>

              <div className="grid grid-cols-1 md:grid-cols-2 gap-4 text-sm">
                <div className="p-3 rounded-xl bg-slate-50 border border-slate-100 space-y-1">
                  <p className="font-bold text-slate-800 text-xs uppercase">Customer Delivery Info</p>
                  <p className="font-semibold text-slate-900">{order.delivery_name}</p>
                  <p className="text-xs text-slate-600 flex items-center gap-1">
                    <Phone className="w-3.5 h-3.5" /> {order.delivery_mobile}
                  </p>
                  <p className="text-xs text-slate-600 flex items-start gap-1">
                    <MapPin className="w-3.5 h-3.5 shrink-0 mt-0.5" />
                    {order.delivery_address}, {order.delivery_district}, {order.delivery_state}
                  </p>
                </div>

                <div className="p-3 rounded-xl bg-slate-50 border border-slate-100 space-y-1.5">
                  <p className="font-bold text-slate-800 text-xs uppercase">Ordered Items</p>
                  {order.items.map((item) => (
                    <div key={item.id} className="flex justify-between text-xs">
                      <span>
                        {item.product_name_snapshot} ({item.quantity} {item.quantity_unit_snapshot} × ₹{item.unit_price_snapshot})
                      </span>
                      <span className="font-bold">₹{Number(item.line_total).toFixed(2)}</span>
                    </div>
                  ))}
                </div>
              </div>

              <div className="flex flex-wrap gap-2 pt-1">
                {order.status === 'pending' && (
                  <>
                    <button
                      type="button"
                      onClick={() => handleStatusChange(order.id, 'accepted')}
                      className="px-4 py-2 rounded-xl bg-green-700 hover:bg-green-800 text-white text-xs font-bold"
                    >
                      Accept Order
                    </button>
                    <button
                      type="button"
                      onClick={() => handleStatusChange(order.id, 'rejected')}
                      className="px-4 py-2 rounded-xl bg-red-50 border border-red-200 text-red-700 hover:bg-red-100 text-xs font-bold"
                    >
                      Reject Order
                    </button>
                  </>
                )}
                {order.status === 'accepted' && (
                  <>
                    <button
                      type="button"
                      onClick={() => handleStatusChange(order.id, 'processing')}
                      className="px-4 py-2 rounded-xl bg-indigo-600 hover:bg-indigo-700 text-white text-xs font-bold"
                    >
                      Mark Processing
                    </button>
                    <button
                      type="button"
                      onClick={() => handleStatusChange(order.id, 'shipped')}
                      className="px-4 py-2 rounded-xl bg-cyan-600 hover:bg-cyan-700 text-white text-xs font-bold"
                    >
                      Mark Shipped
                    </button>
                  </>
                )}
                {order.status === 'processing' && (
                  <button
                    type="button"
                    onClick={() => handleStatusChange(order.id, 'shipped')}
                    className="px-4 py-2 rounded-xl bg-cyan-600 hover:bg-cyan-700 text-white text-xs font-bold"
                  >
                    Mark Shipped
                  </button>
                )}
                {order.status === 'shipped' && (
                  <button
                    type="button"
                    onClick={() => handleStatusChange(order.id, 'delivered')}
                    className="px-4 py-2 rounded-xl bg-green-700 hover:bg-green-800 text-white text-xs font-bold"
                  >
                    Mark Delivered
                  </button>
                )}
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  )
}
