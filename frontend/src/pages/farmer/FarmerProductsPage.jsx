import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { Plus, Edit3, Trash2, Sprout, CheckCircle2, XCircle, X } from 'lucide-react'
import api, { getApiError } from '../../services/api'
import { useAuth } from '../../context/AuthContext'
import { useToast } from '../../context/ToastContext'
import LoadingSpinner from '../../components/LoadingSpinner'
import StatusBadge from '../../components/StatusBadge'

export default function FarmerProductsPage() {
  const { user } = useAuth()
  const toast = useToast()

  const [products, setProducts] = useState([])
  const [categories, setCategories] = useState([])
  const [loading, setLoading] = useState(true)
  const [editing, setEditing] = useState(null)
  const [saving, setSaving] = useState(false)

  const load = async () => {
    try {
      const [pRes, cRes] = await Promise.all([
        api.get('/products/mine'),
        api.get('/products/categories'),
      ])
      setProducts(pRes.data || [])
      setCategories(cRes.data || [])
    } catch (err) {
      toast.error(getApiError(err))
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    load()
  }, [])

  const toggleAvailability = async (product) => {
    const next = product.availability_status === 'available' ? 'sold_out' : 'available'
    try {
      await api.patch(`/products/${product.id}/availability`, null, { params: { status: next } })
      toast.success(`Marked "${product.name}" as ${next.replace('_', ' ')}.`)
      load()
    } catch (err) {
      toast.error(getApiError(err))
    }
  }

  const handleDelete = async (product) => {
    if (!window.confirm(`Delete "${product.name}"?`)) return
    try {
      await api.delete(`/products/${product.id}`)
      toast.success('Product deleted.')
      load()
    } catch (err) {
      toast.error(getApiError(err))
    }
  }

  const handleSaveEdit = async (e) => {
    e.preventDefault()
    if (!editing) return
    setSaving(true)
    try {
      await api.put(`/products/${editing.id}`, {
        category_id: Number(editing.category_id),
        name: editing.name,
        description: editing.description,
        price: Number(editing.price),
        price_unit: editing.price_unit,
        available_quantity: Number(editing.available_quantity),
        quantity_unit: editing.quantity_unit,
        harvest_date: editing.harvest_date || null,
        product_location: editing.product_location,
        availability_status: editing.availability_status,
      })
      toast.success('Product updated successfully.')
      setEditing(null)
      load()
    } catch (err) {
      toast.error(getApiError(err))
    } finally {
      setSaving(false)
    }
  }

  if (loading) return <LoadingSpinner label="Loading your products..." />

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
        <div>
          <h2 className="font-display text-2xl font-bold text-slate-900">My Products</h2>
          <p className="text-sm text-slate-600">Manage prices, stock levels, and availability.</p>
        </div>
        {user?.is_verified_farmer && (
          <Link
            to="/farmer/add-product"
            className="inline-flex items-center gap-2 px-5 py-2.5 rounded-xl bg-green-700 hover:bg-green-800 text-white text-sm font-semibold"
          >
            <Plus className="w-4 h-4" />
            Add Product
          </Link>
        )}
      </div>

      {products.length === 0 ? (
        <div className="agri-card p-12 text-center space-y-3">
          <Sprout className="w-12 h-12 text-green-600/60 mx-auto" />
          <p className="text-slate-600 font-medium">You haven&apos;t added any agricultural products yet.</p>
          {user?.is_verified_farmer ? (
            <Link
              to="/farmer/add-product"
              className="inline-flex items-center gap-2 px-5 py-2.5 rounded-xl bg-green-700 text-white text-sm font-semibold"
            >
              Add Your First Product
            </Link>
          ) : (
            <Link
              to="/farmer/verification"
              className="inline-flex items-center gap-2 px-5 py-2.5 rounded-xl bg-amber-600 text-white text-sm font-semibold"
            >
              Complete Verification First
            </Link>
          )}
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-5">
          {products.map((p) => (
            <div key={p.id} className="agri-card overflow-hidden flex flex-col">
              <div className="h-44 bg-green-50 relative">
                {p.image_url ? (
                  <img src={p.image_url} alt={p.name} className="w-full h-full object-cover" />
                ) : (
                  <div className="w-full h-full flex items-center justify-center text-green-700/50">
                    <Sprout className="w-12 h-12" />
                  </div>
                )}
                <div className="absolute top-3 right-3">
                  <StatusBadge status={p.availability_status} />
                </div>
              </div>
              <div className="p-4 flex-1 flex flex-col space-y-2">
                <p className="text-xs font-bold text-green-700">{p.category_name}</p>
                <h3 className="font-display font-bold text-lg text-slate-900">{p.name}</h3>
                <p className="text-base font-extrabold text-green-800">
                  ₹{Number(p.price).toFixed(2)}{' '}
                  <span className="text-xs font-normal text-slate-500">{p.price_unit}</span>
                </p>
                <p className="text-xs text-slate-600">
                  Available Stock: <strong>{Number(p.available_quantity)} {p.quantity_unit}</strong>
                </p>

                <div className="pt-3 border-t border-slate-100 mt-auto flex flex-wrap gap-2">
                  <button
                    type="button"
                    onClick={() => setEditing({ ...p, harvest_date: p.harvest_date || '' })}
                    className="flex-1 inline-flex items-center justify-center gap-1 py-2 px-3 rounded-xl border border-slate-200 hover:bg-slate-50 text-xs font-semibold"
                  >
                    <Edit3 className="w-3.5 h-3.5" />
                    Edit
                  </button>
                  <button
                    type="button"
                    onClick={() => toggleAvailability(p)}
                    className="flex-1 inline-flex items-center justify-center gap-1 py-2 px-3 rounded-xl bg-green-50 text-green-800 hover:bg-green-100 text-xs font-semibold"
                  >
                    {p.availability_status === 'available' ? (
                      <>
                        <XCircle className="w-3.5 h-3.5" /> Mark Sold Out
                      </>
                    ) : (
                      <>
                        <CheckCircle2 className="w-3.5 h-3.5" /> Mark Available
                      </>
                    )}
                  </button>
                  <button
                    type="button"
                    onClick={() => handleDelete(p)}
                    className="p-2 rounded-xl text-red-600 hover:bg-red-50"
                    title="Delete product"
                  >
                    <Trash2 className="w-4 h-4" />
                  </button>
                </div>
              </div>
            </div>
          ))}
        </div>
      )}

      {editing && (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-slate-900/50">
          <div className="bg-white rounded-2xl max-w-lg w-full p-6 space-y-4 max-h-[90vh] overflow-y-auto shadow-2xl">
            <div className="flex items-center justify-between">
              <h3 className="font-display font-bold text-xl">Edit Product</h3>
              <button type="button" onClick={() => setEditing(null)} className="p-1.5 hover:bg-slate-100 rounded-lg">
                <X className="w-5 h-5" />
              </button>
            </div>
            <form onSubmit={handleSaveEdit} className="space-y-3">
              <div>
                <label className="block text-xs font-semibold text-slate-700 mb-1">Product Name</label>
                <input
                  type="text"
                  required
                  value={editing.name}
                  onChange={(e) => setEditing({ ...editing, name: e.target.value })}
                  className="w-full px-3.5 py-2 rounded-xl border border-slate-300 text-sm"
                />
              </div>
              <div>
                <label className="block text-xs font-semibold text-slate-700 mb-1">Category</label>
                <select
                  value={editing.category_id}
                  onChange={(e) => setEditing({ ...editing, category_id: e.target.value })}
                  className="w-full px-3.5 py-2 rounded-xl border border-slate-300 text-sm bg-white"
                >
                  {categories.map((c) => (
                    <option key={c.id} value={c.id}>{c.name}</option>
                  ))}
                </select>
              </div>
              <div className="grid grid-cols-2 gap-3">
                <div>
                  <label className="block text-xs font-semibold text-slate-700 mb-1">Price (₹)</label>
                  <input
                    type="number"
                    min="0.01"
                    step="0.01"
                    required
                    value={editing.price}
                    onChange={(e) => setEditing({ ...editing, price: e.target.value })}
                    className="w-full px-3.5 py-2 rounded-xl border border-slate-300 text-sm"
                  />
                </div>
                <div>
                  <label className="block text-xs font-semibold text-slate-700 mb-1">Price Unit</label>
                  <input
                    type="text"
                    required
                    value={editing.price_unit}
                    onChange={(e) => setEditing({ ...editing, price_unit: e.target.value })}
                    className="w-full px-3.5 py-2 rounded-xl border border-slate-300 text-sm"
                  />
                </div>
                <div>
                  <label className="block text-xs font-semibold text-slate-700 mb-1">Available Quantity</label>
                  <input
                    type="number"
                    min="0"
                    step="0.5"
                    required
                    value={editing.available_quantity}
                    onChange={(e) => setEditing({ ...editing, available_quantity: e.target.value })}
                    className="w-full px-3.5 py-2 rounded-xl border border-slate-300 text-sm"
                  />
                </div>
                <div>
                  <label className="block text-xs font-semibold text-slate-700 mb-1">Quantity Unit</label>
                  <input
                    type="text"
                    required
                    value={editing.quantity_unit}
                    onChange={(e) => setEditing({ ...editing, quantity_unit: e.target.value })}
                    className="w-full px-3.5 py-2 rounded-xl border border-slate-300 text-sm"
                  />
                </div>
              </div>
              <div>
                <label className="block text-xs font-semibold text-slate-700 mb-1">Description</label>
                <textarea
                  rows={3}
                  required
                  value={editing.description}
                  onChange={(e) => setEditing({ ...editing, description: e.target.value })}
                  className="w-full px-3.5 py-2 rounded-xl border border-slate-300 text-sm"
                />
              </div>
              <div className="flex justify-end gap-2 pt-2">
                <button
                  type="button"
                  onClick={() => setEditing(null)}
                  className="px-4 py-2 rounded-xl border border-slate-300 text-sm font-semibold"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  disabled={saving}
                  className="px-5 py-2 rounded-xl bg-green-700 text-white text-sm font-semibold"
                >
                  {saving ? 'Saving...' : 'Save Changes'}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  )
}
