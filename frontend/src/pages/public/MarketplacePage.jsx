import { useEffect, useState } from 'react'
import { useSearchParams } from 'react-router-dom'
import { Search, SlidersHorizontal, MapPin, RotateCcw } from 'lucide-react'
import api from '../../services/api'
import { useLanguage } from '../../context/LanguageContext'
import ProductCard from '../../components/ProductCard'
import LoadingSpinner from '../../components/LoadingSpinner'

export default function MarketplacePage() {
  const { t } = useLanguage()
  const [searchParams, setSearchParams] = useSearchParams()

  const [categories, setCategories] = useState([])
  const [products, setProducts] = useState([])
  const [total, setTotal] = useState(0)
  const [loading, setLoading] = useState(true)

  const [filters, setFilters] = useState({
    search: searchParams.get('search') || '',
    category_id: searchParams.get('category_id') || '',
    location: searchParams.get('location') || '',
    min_price: searchParams.get('min_price') || '',
    max_price: searchParams.get('max_price') || '',
    verified_only: searchParams.get('verified_only') !== 'false',
    sort_by: searchParams.get('sort_by') || 'recent',
    farmer_id: searchParams.get('farmer_id') || '',
    page: Number(searchParams.get('page') || 1),
  })

  useEffect(() => {
    api.get('/products/categories').then((res) => setCategories(res.data || [])).catch(() => {})
  }, [])

  const fetchProducts = async (activeFilters) => {
    setLoading(true)
    try {
      const params = {
        page: activeFilters.page,
        page_size: 12,
        verified_only: activeFilters.verified_only,
        sort_by: activeFilters.sort_by,
      }
      if (activeFilters.search.trim()) params.search = activeFilters.search.trim()
      if (activeFilters.category_id) params.category_id = Number(activeFilters.category_id)
      if (activeFilters.location.trim()) params.location = activeFilters.location.trim()
      if (activeFilters.min_price !== '') params.min_price = Number(activeFilters.min_price)
      if (activeFilters.max_price !== '') params.max_price = Number(activeFilters.max_price)
      if (activeFilters.farmer_id) params.farmer_id = Number(activeFilters.farmer_id)

      const { data } = await api.get('/products', { params })
      setProducts(data.items || [])
      setTotal(data.total || 0)
    } catch {
      setProducts([])
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    fetchProducts(filters)
  }, [filters.page, filters.category_id, filters.verified_only, filters.sort_by, filters.farmer_id])

  const handleApply = (e) => {
    e.preventDefault()
    const next = { ...filters, page: 1 }
    setFilters(next)
    fetchProducts(next)
  }

  const handleReset = () => {
    const clean = {
      search: '',
      category_id: '',
      location: '',
      min_price: '',
      max_price: '',
      verified_only: true,
      sort_by: 'recent',
      farmer_id: '',
      page: 1,
    }
    setFilters(clean)
    setSearchParams({})
    fetchProducts(clean)
  }

  const totalPages = Math.max(1, Math.ceil(total / 12))

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8 space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-end justify-between gap-4">
        <div>
          <h1 className="font-display text-3xl font-extrabold text-slate-900">
            {t.nav.marketplace}
          </h1>
          <p className="text-sm text-slate-600 mt-1">
            Browse fresh crops directly from verified farmers across states, districts, and villages.
          </p>
        </div>
        <span className="text-sm font-semibold text-green-800 bg-green-100 px-3.5 py-1.5 rounded-full">
          {total} Products Found
        </span>
      </div>

      {/* Filter Bar */}
      <form onSubmit={handleApply} className="agri-card p-4 sm:p-5 space-y-4">
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3">
          <div className="relative">
            <Search className="w-4 h-4 text-slate-400 absolute left-3.5 top-3.5" />
            <input
              type="text"
              value={filters.search}
              onChange={(e) => setFilters({ ...filters, search: e.target.value })}
              placeholder="Search products (e.g. Tomato, Rice)..."
              className="w-full pl-10 pr-3 py-2.5 rounded-xl border border-slate-300 text-sm focus:ring-2 focus:ring-green-600 focus:outline-none"
            />
          </div>

          <select
            value={filters.category_id}
            onChange={(e) => setFilters({ ...filters, category_id: e.target.value, page: 1 })}
            className="w-full px-3.5 py-2.5 rounded-xl border border-slate-300 text-sm bg-white focus:ring-2 focus:ring-green-600 focus:outline-none"
          >
            <option value="">All Categories</option>
            {categories.map((c) => (
              <option key={c.id} value={c.id}>
                {c.name}
              </option>
            ))}
          </select>

          <div className="relative">
            <MapPin className="w-4 h-4 text-slate-400 absolute left-3.5 top-3.5" />
            <input
              type="text"
              value={filters.location}
              onChange={(e) => setFilters({ ...filters, location: e.target.value })}
              placeholder="State, District, or Village..."
              className="w-full pl-10 pr-3 py-2.5 rounded-xl border border-slate-300 text-sm focus:ring-2 focus:ring-green-600 focus:outline-none"
            />
          </div>

          <select
            value={filters.sort_by}
            onChange={(e) => setFilters({ ...filters, sort_by: e.target.value, page: 1 })}
            className="w-full px-3.5 py-2.5 rounded-xl border border-slate-300 text-sm bg-white focus:ring-2 focus:ring-green-600 focus:outline-none"
          >
            <option value="recent">Sort: Recently Added</option>
            <option value="price_asc">Sort: Price Low to High</option>
            <option value="price_desc">Sort: Price High to Low</option>
          </select>
        </div>

        <div className="flex flex-wrap items-center justify-between gap-3 pt-2 border-t border-slate-100">
          <div className="flex flex-wrap items-center gap-3">
            <div className="flex items-center gap-2">
              <input
                type="number"
                min="0"
                placeholder="Min ₹"
                value={filters.min_price}
                onChange={(e) => setFilters({ ...filters, min_price: e.target.value })}
                className="w-28 px-3 py-2 rounded-xl border border-slate-300 text-sm"
              />
              <span className="text-slate-400 text-sm">–</span>
              <input
                type="number"
                min="0"
                placeholder="Max ₹"
                value={filters.max_price}
                onChange={(e) => setFilters({ ...filters, max_price: e.target.value })}
                className="w-28 px-3 py-2 rounded-xl border border-slate-300 text-sm"
              />
            </div>

            <label className="inline-flex items-center gap-2 text-sm text-slate-700 font-medium cursor-pointer">
              <input
                type="checkbox"
                checked={filters.verified_only}
                onChange={(e) => setFilters({ ...filters, verified_only: e.target.checked, page: 1 })}
                className="rounded text-green-700 focus:ring-green-600"
              />
              Verified Farmers Only
            </label>
          </div>

          <div className="flex items-center gap-2">
            <button
              type="button"
              onClick={handleReset}
              className="inline-flex items-center gap-1.5 px-4 py-2 rounded-xl border border-slate-200 text-slate-700 hover:bg-slate-50 text-sm font-medium"
            >
              <RotateCcw className="w-4 h-4" />
              {t.common.resetFilters}
            </button>
            <button
              type="submit"
              className="inline-flex items-center gap-1.5 px-5 py-2 rounded-xl bg-green-700 hover:bg-green-800 text-white text-sm font-semibold"
            >
              <SlidersHorizontal className="w-4 h-4" />
              {t.common.filter}
            </button>
          </div>
        </div>
      </form>

      {loading ? (
        <LoadingSpinner label="Loading fresh produce..." />
      ) : products.length === 0 ? (
        <div className="agri-card p-12 text-center text-slate-600">
          No matching agricultural products found. Try adjusting your location or price filters.
        </div>
      ) : (
        <>
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-6">
            {products.map((product) => (
              <ProductCard key={product.id} product={product} />
            ))}
          </div>

          {totalPages > 1 && (
            <div className="flex items-center justify-center gap-2 pt-4">
              <button
                type="button"
                disabled={filters.page <= 1}
                onClick={() => setFilters({ ...filters, page: filters.page - 1 })}
                className="px-4 py-2 rounded-xl border border-slate-300 text-sm font-semibold disabled:opacity-40"
              >
                Previous
              </button>
              <span className="text-sm font-medium text-slate-700 px-3">
                Page {filters.page} of {totalPages}
              </span>
              <button
                type="button"
                disabled={filters.page >= totalPages}
                onClick={() => setFilters({ ...filters, page: filters.page + 1 })}
                className="px-4 py-2 rounded-xl border border-slate-300 text-sm font-semibold disabled:opacity-40"
              >
                Next
              </button>
            </div>
          )}
        </>
      )}
    </div>
  )
}
