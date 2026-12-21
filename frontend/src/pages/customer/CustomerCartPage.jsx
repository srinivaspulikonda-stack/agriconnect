import { useEffect, useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { Minus, Plus, Trash2, ShoppingBag, CheckCircle2, Sprout } from 'lucide-react'
import api, { getApiError } from '../../services/api'
import { useCart } from '../../context/CartContext'
import { useToast } from '../../context/ToastContext'
import VerifiedBadge from '../../components/VerifiedBadge'
import LoadingSpinner from '../../components/LoadingSpinner'

export default function CustomerCartPage() {
  const { cart, loading, updateItemQuantity, removeItem, refreshCart } = useCart()
  const toast = useToast()
  const navigate = useNavigate()

  const [form, setForm] = useState({
    delivery_name: '',
    delivery_mobile: '',
    delivery_state: '',
    delivery_district: '',
    delivery_address: '',
    delivery_notes: '',
    payment_method: 'cod',
  })
  const [idempotencyKey] = useState(() => `chk-${Date.now()}-${Math.random().toString(36).slice(2, 9)}`)
  const [placing, setPlacing] = useState(false)

  useEffect(() => {
    api
      .get('/customers/me/profile')
      .then((res) => {
        const cp = res.data
        setForm((prev) => ({
          ...prev,
          delivery_name: cp.full_name || '',
          delivery_mobile: cp.mobile_number || '',
          delivery_state: cp.state || '',
          delivery_district: cp.district || '',
          delivery_address: cp.address || '',
        }))
      })
      .catch(() => {})
  }, [])

  const changeQty = async (item, delta) => {
    const next = Math.max(0.5, Number(item.quantity) + delta)
    if (next > Number(item.available_quantity)) {
      toast.error(`Maximum available stock is ${item.available_quantity} ${item.quantity_unit}.`)
      return
    }
    try {
      await updateItemQuantity(item.id, next)
    } catch (err) {
      toast.error(getApiError(err))
    }
  }

  const handleRemove = async (itemId) => {
    try {
      await removeItem(itemId)
      toast.info('Item removed from cart.')
    } catch (err) {
      toast.error(getApiError(err))
    }
  }

  const handleCheckout = async (e) => {
    e.preventDefault()
    setPlacing(true)
    try {
      await api.post('/orders/checkout', { ...form, idempotency_key: idempotencyKey })
      await refreshCart()
      toast.success('Order placed successfully! You can track status in My Orders.')
      navigate('/customer/orders')
    } catch (err) {
      toast.error(getApiError(err))
    } finally {
      setPlacing(false)
    }
  }

  if (loading) return <LoadingSpinner label="Loading your shopping cart..." />

  return (
    <div className="space-y-6">
      <div>
        <h2 className="font-display text-2xl font-bold text-slate-900">Shopping Cart &amp; Checkout</h2>
        <p className="text-sm text-slate-600">Review quantities, verify stock, and confirm your direct farm order.</p>
      </div>

      {cart.items.length === 0 ? (
        <div className="agri-card p-12 text-center space-y-4">
          <ShoppingBag className="w-12 h-12 text-green-600/50 mx-auto" />
          <p className="text-slate-600 font-medium">Your shopping cart is empty.</p>
          <Link
            to="/marketplace"
            className="inline-flex items-center px-6 py-3 rounded-xl bg-green-700 hover:bg-green-800 text-white text-sm font-semibold"
          >
            Browse Agricultural Products
          </Link>
        </div>
      ) : (
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
          <div className="lg:col-span-7 space-y-4">
            {cart.items.map((item) => (
              <div key={item.id} className="agri-card p-4 flex flex-col sm:flex-row gap-4">
                <div className="w-24 h-24 rounded-xl bg-green-50 overflow-hidden shrink-0 flex items-center justify-center">
                  {item.image_url ? (
                    <img src={item.image_url} alt={item.product_name} className="w-full h-full object-cover" />
                  ) : (
                    <Sprout className="w-8 h-8 text-green-700/50" />
                  )}
                </div>

                <div className="flex-1 space-y-1">
                  <div className="flex items-start justify-between gap-2">
                    <Link to={`/marketplace/${item.product_id}`} className="font-display font-bold text-slate-900 hover:text-green-700">
                      {item.product_name}
                    </Link>
                    <button
                      type="button"
                      onClick={() => handleRemove(item.id)}
                      className="p-1.5 rounded-lg text-slate-400 hover:text-red-600 hover:bg-red-50"
                      aria-label="Remove item"
                    >
                      <Trash2 className="w-4 h-4" />
                    </button>
                  </div>
                  <div className="flex items-center gap-2 text-xs text-slate-500">
                    <span>{item.farmer_name}</span>
                    {item.is_verified_farmer && <VerifiedBadge isVerified compact />}
                  </div>
                  <p className="text-sm font-bold text-green-700">
                    ₹{Number(item.price).toFixed(2)} {item.price_unit}
                  </p>
                  {!item.is_in_stock && (
                    <p className="text-xs font-bold text-red-600">
                      Warning: Insufficient stock or unavailable ({item.available_quantity} {item.quantity_unit} left)
                    </p>
                  )}

                  <div className="flex items-center justify-between pt-2">
                    <div className="inline-flex items-center border border-slate-300 rounded-xl overflow-hidden">
                      <button
                        type="button"
                        onClick={() => changeQty(item, -1)}
                        className="p-2 hover:bg-slate-100"
                        aria-label="Decrease quantity"
                      >
                        <Minus className="w-3.5 h-3.5" />
                      </button>
                      <span className="px-3 text-sm font-bold">
                        {Number(item.quantity)} {item.quantity_unit}
                      </span>
                      <button
                        type="button"
                        onClick={() => changeQty(item, 1)}
                        className="p-2 hover:bg-slate-100"
                        aria-label="Increase quantity"
                      >
                        <Plus className="w-3.5 h-3.5" />
                      </button>
                    </div>
                    <p className="font-display font-extrabold text-slate-900">
                      ₹{Number(item.line_total).toFixed(2)}
                    </p>
                  </div>
                </div>
              </div>
            ))}
          </div>

          <div className="lg:col-span-5">
            <form onSubmit={handleCheckout} className="agri-card p-6 space-y-4">
              <h3 className="font-display font-bold text-lg text-slate-900 border-b border-slate-100 pb-3">
                Delivery &amp; Order Summary
              </h3>

              <div className="space-y-2 text-sm border-b border-slate-100 pb-3">
                <div className="flex justify-between text-slate-600">
                  <span>Cart Subtotal ({cart.total_items} items)</span>
                  <span className="font-semibold">₹{Number(cart.subtotal_amount).toFixed(2)}</span>
                </div>
                <div className="flex justify-between text-base font-extrabold text-slate-900">
                  <span>Final Amount</span>
                  <span className="text-green-700">₹{Number(cart.final_amount).toFixed(2)}</span>
                </div>
              </div>

              <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                <div>
                  <label className="block text-xs font-semibold text-slate-700 mb-1">Recipient Name</label>
                  <input
                    type="text"
                    required
                    value={form.delivery_name}
                    onChange={(e) => setForm({ ...form, delivery_name: e.target.value })}
                    className="w-full px-3 py-2 rounded-xl border border-slate-300 text-sm"
                  />
                </div>
                <div>
                  <label className="block text-xs font-semibold text-slate-700 mb-1">Mobile Number</label>
                  <input
                    type="tel"
                    required
                    value={form.delivery_mobile}
                    onChange={(e) => setForm({ ...form, delivery_mobile: e.target.value })}
                    className="w-full px-3 py-2 rounded-xl border border-slate-300 text-sm"
                  />
                </div>
                <div>
                  <label className="block text-xs font-semibold text-slate-700 mb-1">State</label>
                  <input
                    type="text"
                    required
                    value={form.delivery_state}
                    onChange={(e) => setForm({ ...form, delivery_state: e.target.value })}
                    className="w-full px-3 py-2 rounded-xl border border-slate-300 text-sm"
                  />
                </div>
                <div>
                  <label className="block text-xs font-semibold text-slate-700 mb-1">District</label>
                  <input
                    type="text"
                    required
                    value={form.delivery_district}
                    onChange={(e) => setForm({ ...form, delivery_district: e.target.value })}
                    className="w-full px-3 py-2 rounded-xl border border-slate-300 text-sm"
                  />
                </div>
              </div>

              <div>
                <label className="block text-xs font-semibold text-slate-700 mb-1">Delivery Address</label>
                <textarea
                  rows={2}
                  required
                  value={form.delivery_address}
                  onChange={(e) => setForm({ ...form, delivery_address: e.target.value })}
                  className="w-full px-3 py-2 rounded-xl border border-slate-300 text-sm"
                />
              </div>

              <div>
                <label className="block text-xs font-semibold text-slate-700 mb-1">Payment Method</label>
                <select
                  value={form.payment_method}
                  onChange={(e) => setForm({ ...form, payment_method: e.target.value })}
                  className="w-full px-3 py-2 rounded-xl border border-slate-300 text-sm bg-white"
                >
                  <option value="cod">Cash on Delivery (COD)</option>
                  <option value="offline">Offline Direct Arrangement with Farmer</option>
                </select>
              </div>

              <div>
                <label className="block text-xs font-semibold text-slate-700 mb-1">Delivery Notes (Optional)</label>
                <input
                  type="text"
                  value={form.delivery_notes}
                  onChange={(e) => setForm({ ...form, delivery_notes: e.target.value })}
                  placeholder="Preferred time slot or landmark"
                  className="w-full px-3 py-2 rounded-xl border border-slate-300 text-sm"
                />
              </div>

              <button
                type="submit"
                disabled={placing || cart.items.some((i) => !i.is_in_stock)}
                className="w-full inline-flex items-center justify-center gap-2 py-3 px-4 rounded-xl bg-green-700 hover:bg-green-800 disabled:opacity-50 text-white font-bold text-sm shadow-sm"
              >
                <CheckCircle2 className="w-4 h-4" />
                {placing ? 'Confirming Order...' : 'Confirm & Place Order'}
              </button>
            </form>
          </div>
        </div>
      )}
    </div>
  )
}
