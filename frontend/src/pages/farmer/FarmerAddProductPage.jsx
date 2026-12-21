import { useEffect, useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { ShieldAlert, Upload, PlusCircle } from 'lucide-react'
import api, { getApiError } from '../../services/api'
import { useAuth } from '../../context/AuthContext'
import { useToast } from '../../context/ToastContext'

export default function FarmerAddProductPage() {
  const { user } = useAuth()
  const toast = useToast()
  const navigate = useNavigate()

  const [categories, setCategories] = useState([])
  const [uploadingImg, setUploadingImg] = useState(false)
  const [submitting, setSubmitting] = useState(false)
  const [form, setForm] = useState({
    category_id: '',
    name: '',
    description: '',
    image_url: '',
    price: '',
    price_unit: 'per kg',
    available_quantity: '',
    quantity_unit: 'kg',
    harvest_date: '',
    state: '',
    district: '',
    village: '',
    product_location: '',
    availability_status: 'available',
  })

  useEffect(() => {
    api.get('/products/categories').then((res) => {
      const list = res.data || []
      setCategories(list)
      if (list.length > 0) {
        setForm((prev) => ({ ...prev, category_id: String(list[0].id) }))
      }
    })
    if (user?.is_verified_farmer) {
      api.get('/farmers/me/profile').then((res) => {
        const fp = res.data
        setForm((prev) => ({
          ...prev,
          state: fp.state || '',
          district: fp.district || '',
          village: fp.village || '',
          product_location: `${fp.village}, ${fp.district}, ${fp.state}`,
        }))
      }).catch(() => {})
    }
  }, [user?.is_verified_farmer])

  if (!user?.is_verified_farmer) {
    return (
      <div className="max-w-2xl agri-card p-8 text-center space-y-4">
        <ShieldAlert className="w-12 h-12 text-amber-600 mx-auto" />
        <h2 className="font-display text-2xl font-bold text-slate-900">Verification Required</h2>
        <p className="text-sm text-slate-600">
          Only administrator-verified farmers can add and publish products on Smart Farmer Connect.
          Your current verification status is:{' '}
          <strong className="uppercase">{user?.verification_status || 'not_submitted'}</strong>.
        </p>
        <Link
          to="/farmer/verification"
          className="inline-flex items-center px-6 py-3 rounded-xl bg-green-700 hover:bg-green-800 text-white text-sm font-semibold"
        >
          Complete Verification
        </Link>
      </div>
    )
  }

  const handleImageUpload = async (e) => {
    const file = e.target.files?.[0]
    if (!file) return
    setUploadingImg(true)
    try {
      const fd = new FormData()
      fd.append('file', file)
      const { data } = await api.post('/products/upload-image', fd)
      setForm((prev) => ({ ...prev, image_url: data.image_url }))
      toast.success('Product image uploaded.')
    } catch (err) {
      toast.error(getApiError(err))
    } finally {
      setUploadingImg(false)
    }
  }

  const handleSubmit = async (e) => {
    e.preventDefault()
    if (Number(form.price) <= 0) {
      toast.error('Price must be greater than zero.')
      return
    }
    if (Number(form.available_quantity) < 0) {
      toast.error('Available quantity cannot be negative.')
      return
    }
    setSubmitting(true)
    try {
      await api.post('/products', {
        ...form,
        category_id: Number(form.category_id),
        price: Number(form.price),
        available_quantity: Number(form.available_quantity),
        harvest_date: form.harvest_date || null,
      })
      toast.success('Product published to the marketplace!')
      navigate('/farmer/products')
    } catch (err) {
      toast.error(getApiError(err))
    } finally {
      setSubmitting(false)
    }
  }

  return (
    <div className="max-w-3xl space-y-6">
      <div>
        <h2 className="font-display text-2xl font-bold text-slate-900">Add Agricultural Product</h2>
        <p className="text-sm text-slate-600">Publish fresh produce directly to customers.</p>
      </div>

      <form onSubmit={handleSubmit} className="agri-card p-6 space-y-4">
        <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
          <div>
            <label className="block text-sm font-semibold text-slate-700 mb-1">Product Name</label>
            <input
              type="text"
              required
              minLength={2}
              value={form.name}
              onChange={(e) => setForm({ ...form, name: e.target.value })}
              placeholder="e.g. Organic Guntur Tomatoes"
              className="w-full px-3.5 py-2.5 rounded-xl border border-slate-300 text-sm"
            />
          </div>
          <div>
            <label className="block text-sm font-semibold text-slate-700 mb-1">Category</label>
            <select
              required
              value={form.category_id}
              onChange={(e) => setForm({ ...form, category_id: e.target.value })}
              className="w-full px-3.5 py-2.5 rounded-xl border border-slate-300 text-sm bg-white"
            >
              {categories.map((c) => (
                <option key={c.id} value={c.id}>{c.name}</option>
              ))}
            </select>
          </div>
        </div>

        <div>
          <label className="block text-sm font-semibold text-slate-700 mb-1">Description</label>
          <textarea
            rows={3}
            required
            minLength={10}
            value={form.description}
            onChange={(e) => setForm({ ...form, description: e.target.value })}
            placeholder="Describe freshness, cultivation method, grading, and packaging..."
            className="w-full px-3.5 py-2.5 rounded-xl border border-slate-300 text-sm"
          />
        </div>

        <div>
          <label className="block text-sm font-semibold text-slate-700 mb-1">Product Image</label>
          <div className="flex flex-wrap items-center gap-4">
            <label className="inline-flex items-center gap-2 px-4 py-2.5 rounded-xl border border-slate-300 text-sm font-semibold cursor-pointer hover:bg-slate-50">
              <Upload className="w-4 h-4 text-green-700" />
              {uploadingImg ? 'Uploading...' : 'Upload Product Photo'}
              <input type="file" accept="image/*" onChange={handleImageUpload} className="hidden" />
            </label>
            {form.image_url && (
              <img src={form.image_url} alt="Preview" className="w-16 h-16 rounded-xl object-cover border" />
            )}
          </div>
        </div>

        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
          <div>
            <label className="block text-sm font-semibold text-slate-700 mb-1">Price (₹)</label>
            <input
              type="number"
              min="0.01"
              step="0.01"
              required
              value={form.price}
              onChange={(e) => setForm({ ...form, price: e.target.value })}
              className="w-full px-3.5 py-2.5 rounded-xl border border-slate-300 text-sm"
            />
          </div>
          <div>
            <label className="block text-sm font-semibold text-slate-700 mb-1">Price Unit</label>
            <input
              type="text"
              required
              value={form.price_unit}
              onChange={(e) => setForm({ ...form, price_unit: e.target.value })}
              placeholder="per kg / per quintal"
              className="w-full px-3.5 py-2.5 rounded-xl border border-slate-300 text-sm"
            />
          </div>
          <div>
            <label className="block text-sm font-semibold text-slate-700 mb-1">Available Quantity</label>
            <input
              type="number"
              min="0"
              step="0.5"
              required
              value={form.available_quantity}
              onChange={(e) => setForm({ ...form, available_quantity: e.target.value })}
              className="w-full px-3.5 py-2.5 rounded-xl border border-slate-300 text-sm"
            />
          </div>
          <div>
            <label className="block text-sm font-semibold text-slate-700 mb-1">Quantity Unit</label>
            <input
              type="text"
              required
              value={form.quantity_unit}
              onChange={(e) => setForm({ ...form, quantity_unit: e.target.value })}
              placeholder="kg / dozen / bunch"
              className="w-full px-3.5 py-2.5 rounded-xl border border-slate-300 text-sm"
            />
          </div>
        </div>

        <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
          <div>
            <label className="block text-sm font-semibold text-slate-700 mb-1">Harvest Date</label>
            <input
              type="date"
              value={form.harvest_date}
              onChange={(e) => setForm({ ...form, harvest_date: e.target.value })}
              className="w-full px-3.5 py-2.5 rounded-xl border border-slate-300 text-sm"
            />
          </div>
          <div>
            <label className="block text-sm font-semibold text-slate-700 mb-1">Availability Status</label>
            <select
              value={form.availability_status}
              onChange={(e) => setForm({ ...form, availability_status: e.target.value })}
              className="w-full px-3.5 py-2.5 rounded-xl border border-slate-300 text-sm bg-white"
            >
              <option value="available">Available</option>
              <option value="sold_out">Sold Out</option>
            </select>
          </div>
        </div>

        <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
          <div>
            <label className="block text-sm font-semibold text-slate-700 mb-1">State</label>
            <input
              type="text"
              required
              value={form.state}
              onChange={(e) => setForm({ ...form, state: e.target.value })}
              className="w-full px-3.5 py-2.5 rounded-xl border border-slate-300 text-sm"
            />
          </div>
          <div>
            <label className="block text-sm font-semibold text-slate-700 mb-1">District</label>
            <input
              type="text"
              required
              value={form.district}
              onChange={(e) => setForm({ ...form, district: e.target.value })}
              className="w-full px-3.5 py-2.5 rounded-xl border border-slate-300 text-sm"
            />
          </div>
          <div>
            <label className="block text-sm font-semibold text-slate-700 mb-1">Village</label>
            <input
              type="text"
              required
              value={form.village}
              onChange={(e) => setForm({ ...form, village: e.target.value })}
              className="w-full px-3.5 py-2.5 rounded-xl border border-slate-300 text-sm"
            />
          </div>
        </div>

        <div>
          <label className="block text-sm font-semibold text-slate-700 mb-1">Product Location Label</label>
          <input
            type="text"
            required
            value={form.product_location}
            onChange={(e) => setForm({ ...form, product_location: e.target.value })}
            className="w-full px-3.5 py-2.5 rounded-xl border border-slate-300 text-sm"
          />
        </div>

        <button
          type="submit"
          disabled={submitting || uploadingImg}
          className="inline-flex items-center gap-2 px-6 py-3 rounded-xl bg-green-700 hover:bg-green-800 disabled:opacity-60 text-white text-sm font-semibold shadow-sm"
        >
          <PlusCircle className="w-4 h-4" />
          {submitting ? 'Publishing...' : 'Publish Product'}
        </button>
      </form>
    </div>
  )
}
