import { useEffect, useState } from 'react'
import { Link, useNavigate, useParams } from 'react-router-dom'
import {
  MapPin,
  Calendar,
  ShoppingCart,
  Zap,
  MessageSquare,
  Star,
  Sprout,
  ArrowLeft,
  Flag,
} from 'lucide-react'
import api, { getApiError } from '../../services/api'
import { useAuth } from '../../context/AuthContext'
import { useCart } from '../../context/CartContext'
import { useLanguage } from '../../context/LanguageContext'
import { useToast } from '../../context/ToastContext'
import VerifiedBadge from '../../components/VerifiedBadge'
import LoadingSpinner from '../../components/LoadingSpinner'

export default function ProductDetailPage() {
  const { id } = useParams()
  const { user, isAuthenticated } = useAuth()
  const { addToCart } = useCart()
  const { t } = useLanguage()
  const toast = useToast()
  const navigate = useNavigate()

  const [product, setProduct] = useState(null)
  const [reviewsData, setReviewsData] = useState({ stats: { average_rating: 0, total_reviews: 0 }, reviews: [] })
  const [qty, setQty] = useState(1)
  const [loading, setLoading] = useState(true)
  const [busy, setBusy] = useState(false)

  useEffect(() => {
    let active = true
    const load = async () => {
      setLoading(true)
      try {
        const [pRes, rRes] = await Promise.all([
          api.get(`/products/${id}`),
          api.get(`/reviews/product/${id}`),
        ])
        if (active) {
          setProduct(pRes.data)
          setReviewsData(rRes.data)
        }
      } catch (err) {
        toast.error(getApiError(err, 'Product not found.'))
      } finally {
        if (active) setLoading(false)
      }
    }
    load()
    return () => {
      active = false
    }
  }, [id])

  const ensureCustomerLogin = () => {
    if (!isAuthenticated) {
      toast.info('Please log in as a customer to continue.')
      navigate('/login')
      return false
    }
    if (user.role !== 'customer') {
      toast.error('Only customer accounts can add items to cart or message farmers as buyers.')
      return false
    }
    return true
  }

  const handleAddToCart = async (goCheckout = false) => {
    if (!ensureCustomerLogin()) return
    setBusy(true)
    try {
      await addToCart(product.id, Number(qty))
      toast.success(`Added ${qty} ${product.quantity_unit} of ${product.name} to cart.`)
      if (goCheckout) {
        navigate('/customer/cart')
      }
    } catch (err) {
      toast.error(getApiError(err))
    } finally {
      setBusy(false)
    }
  }

  const handleContactFarmer = async () => {
    if (!ensureCustomerLogin()) return
    setBusy(true)
    try {
      const { data } = await api.post('/messages/conversations', {
        farmer_id: product.farmer_id,
        product_id: product.id,
      })
      navigate(`/customer/messages?conversation=${data.id}`)
    } catch (err) {
      toast.error(getApiError(err))
    } finally {
      setBusy(false)
    }
  }

  const handleReportProduct = async () => {
    if (!isAuthenticated) {
      navigate('/login')
      return
    }
    const reason = window.prompt('Please specify why you are reporting this listing:')
    if (!reason || reason.trim().length < 3) return
    try {
      await api.post('/community/reports', {
        target_type: 'product',
        target_id: product.id,
        reason: reason.trim(),
      })
      toast.success('Report submitted to administrators.')
    } catch (err) {
      toast.error(getApiError(err))
    }
  }

  if (loading) return <LoadingSpinner fullScreen label="Loading product details..." />
  if (!product) {
    return (
      <div className="max-w-4xl mx-auto px-4 py-16 text-center">
        <p className="text-slate-600 mb-4">Product not found or unavailable.</p>
        <Link to="/marketplace" className="text-green-700 font-bold hover:underline">
          Return to Marketplace
        </Link>
      </div>
    )
  }

  const isSoldOut = product.availability_status === 'sold_out' || Number(product.available_quantity) <= 0

  return (
    <div className="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8 py-8 space-y-8">
      <Link
        to="/marketplace"
        className="inline-flex items-center gap-1.5 text-sm font-semibold text-green-700 hover:underline"
      >
        <ArrowLeft className="w-4 h-4" />
        Back to Marketplace
      </Link>

      <div className="grid grid-cols-1 lg:grid-cols-12 gap-8">
        <div className="lg:col-span-6">
          <div className="agri-card overflow-hidden h-80 sm:h-[420px] bg-green-50 flex items-center justify-center">
            {product.image_url ? (
              <img src={product.image_url} alt={product.name} className="w-full h-full object-cover" />
            ) : (
              <div className="text-center text-green-700/70">
                <Sprout className="w-16 h-16 mx-auto mb-2" />
                <p className="text-sm font-medium">{product.category_name}</p>
              </div>
            )}
          </div>
        </div>

        <div className="lg:col-span-6 space-y-5">
          <div className="agri-card p-6 space-y-4">
            <div className="flex items-start justify-between gap-3">
              <div>
                <span className="inline-block px-2.5 py-1 rounded-full bg-green-100 text-green-800 text-xs font-bold mb-2">
                  {product.category_name}
                </span>
                <h1 className="font-display text-2xl sm:text-3xl font-extrabold text-slate-900">
                  {product.name}
                </h1>
              </div>
              <button
                type="button"
                onClick={handleReportProduct}
                title="Report listing"
                className="p-2 rounded-lg text-slate-400 hover:text-red-600 hover:bg-red-50"
              >
                <Flag className="w-4 h-4" />
              </button>
            </div>

            <div className="flex items-baseline gap-2">
              <span className="text-3xl font-extrabold text-green-700">₹{Number(product.price).toFixed(2)}</span>
              <span className="text-sm text-slate-500">{product.price_unit}</span>
            </div>

            <p className="text-sm text-slate-700 leading-relaxed whitespace-pre-line">
              {product.description}
            </p>

            <div className="grid grid-cols-2 gap-3 pt-2 text-sm">
              <div className="p-3 rounded-xl bg-slate-50 border border-slate-100">
                <p className="text-xs text-slate-500">Available Stock</p>
                <p className="font-bold text-slate-900">
                  {isSoldOut ? 'Sold Out' : `${Number(product.available_quantity)} ${product.quantity_unit}`}
                </p>
              </div>
              <div className="p-3 rounded-xl bg-slate-50 border border-slate-100">
                <p className="text-xs text-slate-500 flex items-center gap-1">
                  <Calendar className="w-3.5 h-3.5" /> Harvest Date
                </p>
                <p className="font-bold text-slate-900">{product.harvest_date || 'Freshly Harvested'}</p>
              </div>
            </div>

            {!isSoldOut && (
              <div className="pt-2 space-y-3">
                <div className="flex items-center gap-3">
                  <label className="text-sm font-semibold text-slate-700">
                    Quantity ({product.quantity_unit}):
                  </label>
                  <input
                    type="number"
                    min="0.5"
                    step="0.5"
                    max={Number(product.available_quantity)}
                    value={qty}
                    onChange={(e) => setQty(Math.max(0.5, Number(e.target.value)))}
                    className="w-24 px-3 py-2 rounded-xl border border-slate-300 text-sm font-semibold"
                  />
                </div>
                <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                  <button
                    type="button"
                    disabled={busy}
                    onClick={() => handleAddToCart(false)}
                    className="inline-flex items-center justify-center gap-2 py-3 px-4 rounded-xl border-2 border-green-700 text-green-800 hover:bg-green-50 font-bold text-sm transition-colors"
                  >
                    <ShoppingCart className="w-4 h-4" />
                    {t.common.addToCart}
                  </button>
                  <button
                    type="button"
                    disabled={busy}
                    onClick={() => handleAddToCart(true)}
                    className="inline-flex items-center justify-center gap-2 py-3 px-4 rounded-xl bg-green-700 hover:bg-green-800 text-white font-bold text-sm transition-colors shadow-sm"
                  >
                    <Zap className="w-4 h-4" />
                    {t.common.buyNow}
                  </button>
                </div>
              </div>
            )}

            <button
              type="button"
              disabled={busy}
              onClick={handleContactFarmer}
              className="w-full inline-flex items-center justify-center gap-2 py-2.5 px-4 rounded-xl bg-slate-100 hover:bg-slate-200 text-slate-800 font-semibold text-sm transition-colors"
            >
              <MessageSquare className="w-4 h-4 text-green-700" />
              {t.common.contactFarmer}
            </button>
          </div>

          {/* Farmer Info Card */}
          <div className="agri-card p-5 flex flex-col sm:flex-row sm:items-center justify-between gap-4">
            <div className="flex items-center gap-3.5">
              {product.farmer.profile_image_url ? (
                <img
                  src={product.farmer.profile_image_url}
                  alt={product.farmer.full_name}
                  className="w-14 h-14 rounded-full object-cover border border-green-200"
                />
              ) : (
                <div className="w-14 h-14 rounded-full bg-green-100 text-green-800 font-bold text-xl flex items-center justify-center">
                  {product.farmer.full_name.charAt(0)}
                </div>
              )}
              <div>
                <div className="flex flex-wrap items-center gap-2 mb-1">
                  <h2 className="font-display font-bold text-slate-900">{product.farmer.full_name}</h2>
                  <VerifiedBadge isVerified={product.farmer.is_verified} compact />
                </div>
                <p className="text-xs text-slate-600 flex items-center gap-1">
                  <MapPin className="w-3.5 h-3.5 text-green-700" />
                  {product.farmer.village}, {product.farmer.district}, {product.farmer.state}
                </p>
              </div>
            </div>
            <div className="text-left sm:text-right">
              <div className="inline-flex items-center gap-1 text-sm font-bold text-amber-600">
                <Star className="w-4 h-4 fill-amber-400 text-amber-500" />
                {Number(product.farmer.average_rating || 0).toFixed(1)}
              </div>
              <p className="text-xs text-slate-500">{product.farmer.total_reviews} Farmer Reviews</p>
            </div>
          </div>
        </div>
      </div>

      {/* Customer Reviews Section */}
      <div className="agri-card p-6 sm:p-8 space-y-5">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2 border-b border-slate-100 pb-4">
          <div>
            <h2 className="font-display text-xl font-bold text-slate-900">Customer Reviews</h2>
            <p className="text-xs text-slate-500">Verified reviews from customers with delivered orders.</p>
          </div>
          <div className="flex items-center gap-2">
            <Star className="w-5 h-5 fill-amber-400 text-amber-500" />
            <span className="text-lg font-bold text-slate-900">
              {Number(reviewsData.stats?.average_rating || 0).toFixed(1)} / 5
            </span>
            <span className="text-sm text-slate-500">({reviewsData.stats?.total_reviews || 0} reviews)</span>
          </div>
        </div>

        {reviewsData.reviews.length === 0 ? (
          <p className="text-sm text-slate-500">No reviews for this product yet.</p>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {reviewsData.reviews.map((rev) => (
              <div key={rev.id} className="p-4 rounded-xl bg-slate-50 border border-slate-100 space-y-2">
                <div className="flex items-center justify-between">
                  <span className="font-semibold text-sm text-slate-900">{rev.customer_name}</span>
                  <span className="inline-flex items-center gap-1 text-xs font-bold text-amber-600">
                    {'★'.repeat(rev.rating)}
                    {'☆'.repeat(5 - rev.rating)}
                  </span>
                </div>
                <p className="text-sm text-slate-700">{rev.description}</p>
                <p className="text-[11px] text-slate-400">
                  {new Date(rev.created_at).toLocaleDateString()}
                </p>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  )
}
