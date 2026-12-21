import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { ShoppingCart, Package, CheckCircle2, MessageSquare, Store, ArrowRight } from 'lucide-react'
import api from '../../services/api'
import { useCart } from '../../context/CartContext'
import LoadingSpinner from '../../components/LoadingSpinner'
import StatusBadge from '../../components/StatusBadge'

export default function CustomerOverviewPage() {
  const { cart } = useCart()
  const [orders, setOrders] = useState([])
  const [unreadMsgs, setUnreadMsgs] = useState(0)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    Promise.all([api.get('/orders/customer'), api.get('/messages/unread-count')])
      .then(([oRes, mRes]) => {
        setOrders(oRes.data || [])
        setUnreadMsgs(mRes.data?.unread_count || 0)
      })
      .catch(() => {})
      .finally(() => setLoading(false))
  }, [])

  if (loading) return <LoadingSpinner label="Loading your dashboard..." />

  const activeOrders = orders.filter((o) => ['pending', 'accepted', 'processing', 'shipped'].includes(o.status)).length
  const completedOrders = orders.filter((o) => o.status === 'delivered').length

  return (
    <div className="space-y-6">
      <div>
        <h2 className="font-display text-2xl font-bold text-slate-900">Customer Dashboard</h2>
        <p className="text-sm text-slate-600">Track fresh farm orders, manage your cart, and connect with verified farmers.</p>
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <div className="agri-card p-5 flex items-center gap-4">
          <div className="w-11 h-11 rounded-xl bg-green-100 text-green-700 flex items-center justify-center">
            <ShoppingCart className="w-5 h-5" />
          </div>
          <div>
            <p className="text-xs font-semibold text-slate-500">Cart Items</p>
            <p className="font-display text-2xl font-extrabold">{cart.total_items}</p>
          </div>
        </div>
        <div className="agri-card p-5 flex items-center gap-4">
          <div className="w-11 h-11 rounded-xl bg-blue-100 text-blue-700 flex items-center justify-center">
            <Package className="w-5 h-5" />
          </div>
          <div>
            <p className="text-xs font-semibold text-slate-500">Active Orders</p>
            <p className="font-display text-2xl font-extrabold">{activeOrders}</p>
          </div>
        </div>
        <div className="agri-card p-5 flex items-center gap-4">
          <div className="w-11 h-11 rounded-xl bg-emerald-100 text-emerald-700 flex items-center justify-center">
            <CheckCircle2 className="w-5 h-5" />
          </div>
          <div>
            <p className="text-xs font-semibold text-slate-500">Delivered Orders</p>
            <p className="font-display text-2xl font-extrabold">{completedOrders}</p>
          </div>
        </div>
        <div className="agri-card p-5 flex items-center gap-4">
          <div className="w-11 h-11 rounded-xl bg-amber-100 text-amber-700 flex items-center justify-center">
            <MessageSquare className="w-5 h-5" />
          </div>
          <div>
            <p className="text-xs font-semibold text-slate-500">Unread Messages</p>
            <p className="font-display text-2xl font-extrabold">{unreadMsgs}</p>
          </div>
        </div>
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
        <Link to="/marketplace" className="agri-card p-5 hover:border-green-400 flex items-center justify-between">
          <div className="flex items-center gap-3">
            <Store className="w-6 h-6 text-green-700" />
            <div>
              <h3 className="font-bold text-slate-900">Browse Marketplace</h3>
              <p className="text-xs text-slate-500">Explore fresh produce from verified farmers</p>
            </div>
          </div>
          <ArrowRight className="w-5 h-5 text-green-700" />
        </Link>
        <Link to="/customer/cart" className="agri-card p-5 hover:border-green-400 flex items-center justify-between">
          <div className="flex items-center gap-3">
            <ShoppingCart className="w-6 h-6 text-green-700" />
            <div>
              <h3 className="font-bold text-slate-900">Go to Shopping Cart</h3>
              <p className="text-xs text-slate-500">Subtotal: ₹{Number(cart.subtotal_amount || 0).toFixed(2)}</p>
            </div>
          </div>
          <ArrowRight className="w-5 h-5 text-green-700" />
        </Link>
      </div>

      <div className="agri-card p-6 space-y-4">
        <div className="flex items-center justify-between">
          <h3 className="font-display font-bold text-lg">Recent Orders</h3>
          <Link to="/customer/orders" className="text-sm font-semibold text-green-700 hover:underline">
            View All Orders
          </Link>
        </div>
        {orders.length === 0 ? (
          <p className="text-sm text-slate-500">You have not placed any orders yet.</p>
        ) : (
          <div className="space-y-2.5">
            {orders.slice(0, 5).map((o) => (
              <div key={o.id} className="p-3.5 rounded-xl bg-slate-50 border border-slate-100 flex items-center justify-between">
                <div>
                  <p className="font-bold text-sm text-slate-900">{o.order_number}</p>
                  <p className="text-xs text-slate-500">Farmer: {o.farmer_name} • ₹{Number(o.total_amount).toFixed(2)}</p>
                </div>
                <StatusBadge status={o.status} />
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  )
}
