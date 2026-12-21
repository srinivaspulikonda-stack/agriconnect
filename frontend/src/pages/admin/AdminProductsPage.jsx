import { useEffect, useState } from 'react'
import { Search, EyeOff, RotateCcw } from 'lucide-react'
import api, { getApiError } from '../../services/api'
import { useToast } from '../../context/ToastContext'
import LoadingSpinner from '../../components/LoadingSpinner'

export default function AdminProductsPage() {
  const toast = useToast()
  const [products, setProducts] = useState([])
  const [search, setSearch] = useState('')
  const [loading, setLoading] = useState(true)

  const load = async (q = search) => {
    setLoading(true)
    try {
      const params = { include_inactive: true }
      if (q.trim()) params.search = q.trim()
      const { data } = await api.get('/admin/products', { params })
      setProducts(data || [])
    } catch (err) {
      toast.error(getApiError(err))
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    load('')
  }, [])

  const toggleProduct = async (p) => {
    try {
      await api.patch(`/admin/products/${p.id}/toggle`, null, { params: { is_active: !p.is_active } })
      toast.success(`Product ${p.is_active ? 'deactivated' : 'restored'}.`)
      load()
    } catch (err) {
      toast.error(getApiError(err))
    }
  }

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
        <div>
          <h2 className="font-display text-2xl font-bold text-slate-900">Product Management</h2>
          <p className="text-sm text-slate-600">Moderate marketplace listings across all farmers.</p>
        </div>
        <div className="flex gap-2">
          <div className="relative">
            <Search className="w-4 h-4 text-slate-400 absolute left-3 top-3" />
            <input
              type="text"
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              placeholder="Search products..."
              className="pl-9 pr-3 py-2 rounded-xl border border-slate-300 text-sm"
            />
          </div>
          <button type="button" onClick={() => load(search)} className="px-4 py-2 rounded-xl bg-green-700 text-white text-sm font-semibold">
            Search
          </button>
        </div>
      </div>

      {loading ? (
        <LoadingSpinner label="Loading products..." />
      ) : (
        <div className="agri-card overflow-x-auto">
          <table className="w-full text-sm text-left">
            <thead className="bg-slate-50 border-b border-slate-200 text-xs uppercase text-slate-500">
              <tr>
                <th className="px-4 py-3">Product</th>
                <th className="px-4 py-3">Farmer</th>
                <th className="px-4 py-3">Price / Stock</th>
                <th className="px-4 py-3">State</th>
                <th className="px-4 py-3 text-right">Actions</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {products.map((p) => (
                <tr key={p.id}>
                  <td className="px-4 py-3">
                    <p className="font-bold text-slate-900">{p.name}</p>
                    <p className="text-xs text-slate-500">{p.category_name}</p>
                  </td>
                  <td className="px-4 py-3 text-xs text-slate-600">
                    {p.farmer?.full_name} ({p.district})
                  </td>
                  <td className="px-4 py-3 text-xs">
                    <p className="font-bold text-green-700">₹{Number(p.price).toFixed(2)} {p.price_unit}</p>
                    <p className="text-slate-500">{Number(p.available_quantity)} {p.quantity_unit}</p>
                  </td>
                  <td className="px-4 py-3">
                    <span className={`px-2 py-0.5 rounded-full text-xs font-bold ${
                      p.is_active ? 'bg-green-100 text-green-800' : 'bg-red-100 text-red-700'
                    }`}>
                      {p.is_active ? 'Active' : 'Removed'}
                    </span>
                  </td>
                  <td className="px-4 py-3 text-right">
                    <button
                      type="button"
                      onClick={() => toggleProduct(p)}
                      className={`inline-flex items-center gap-1 px-3 py-1.5 rounded-xl text-xs font-bold ${
                        p.is_active ? 'bg-red-50 text-red-700 hover:bg-red-100' : 'bg-green-50 text-green-800 hover:bg-green-100'
                      }`}
                    >
                      {p.is_active ? <><EyeOff className="w-3.5 h-3.5" /> Remove</> : <><RotateCcw className="w-3.5 h-3.5" /> Restore</>}
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  )
}
