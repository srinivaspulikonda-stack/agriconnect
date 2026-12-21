import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import {
  Package,
  CheckCircle2,
  Clock,
  Truck,
  IndianRupee,
  ShieldAlert,
  PlusCircle,
  ArrowRight,
} from 'lucide-react'
import api from '../../services/api'
import LoadingSpinner from '../../components/LoadingSpinner'
import VerifiedBadge from '../../components/VerifiedBadge'

export default function FarmerOverviewPage() {
  const [stats, setStats] = useState(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    api
      .get('/farmers/me/dashboard')
      .then((res) => setStats(res.data))
      .catch(() => {})
      .finally(() => setLoading(false))
  }, [])

  if (loading) return <LoadingSpinner label="Loading farmer overview..." />

  const cards = [
    { label: 'Total Products', value: stats?.total_products ?? 0, icon: Package, color: 'text-green-700 bg-green-100' },
    { label: 'Available Products', value: stats?.available_products ?? 0, icon: CheckCircle2, color: 'text-emerald-700 bg-emerald-100' },
    { label: 'Pending Orders', value: stats?.pending_orders ?? 0, icon: Clock, color: 'text-amber-700 bg-amber-100' },
    { label: 'Accepted / Active Orders', value: stats?.accepted_orders ?? 0, icon: Truck, color: 'text-blue-700 bg-blue-100' },
    { label: 'Completed Orders', value: stats?.completed_orders ?? 0, icon: CheckCircle2, color: 'text-teal-700 bg-teal-100' },
    { label: 'Total Sales', value: `₹${Number(stats?.total_sales || 0).toFixed(2)}`, icon: IndianRupee, color: 'text-green-800 bg-green-100' },
  ]

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
        <div>
          <h2 className="font-display text-2xl font-bold text-slate-900">Farmer Dashboard Overview</h2>
          <p className="text-sm text-slate-600">Real-time summary of your farm store, verification, and orders.</p>
        </div>
        {stats && <VerifiedBadge isVerified={stats.is_verified} status={stats.verification_status} />}
      </div>

      {stats && !stats.is_verified && (
        <div className="p-5 rounded-2xl bg-amber-50 border border-amber-200 flex flex-col sm:flex-row sm:items-center justify-between gap-4">
          <div className="flex items-start gap-3">
            <ShieldAlert className="w-6 h-6 text-amber-700 shrink-0 mt-0.5" />
            <div>
              <h3 className="font-bold text-amber-950">
                {stats.verification_status === 'pending'
                  ? 'Verification Under Administrator Review'
                  : stats.verification_status === 'rejected'
                    ? 'Verification Needs Correction'
                    : 'Complete Verification to Start Selling'}
              </h3>
              <p className="text-sm text-amber-800 mt-0.5">
                Only verified farmers can publish agricultural products on the marketplace.
              </p>
            </div>
          </div>
          <Link
            to="/farmer/verification"
            className="inline-flex items-center gap-1.5 px-4 py-2.5 rounded-xl bg-amber-600 hover:bg-amber-700 text-white text-sm font-semibold shrink-0"
          >
            Go to Verification
            <ArrowRight className="w-4 h-4" />
          </Link>
        </div>
      )}

      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-5">
        {cards.map((c, idx) => {
          const Icon = c.icon
          return (
            <div key={idx} className="agri-card p-5 flex items-center gap-4">
              <div className={`w-12 h-12 rounded-2xl flex items-center justify-center shrink-0 ${c.color}`}>
                <Icon className="w-6 h-6" />
              </div>
              <div>
                <p className="text-xs font-semibold text-slate-500 uppercase tracking-wide">{c.label}</p>
                <p className="font-display text-2xl font-extrabold text-slate-900 mt-0.5">{c.value}</p>
              </div>
            </div>
          )
        })}
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
        <Link
          to="/farmer/add-product"
          className="agri-card p-5 hover:border-green-400 transition-colors flex items-center justify-between"
        >
          <div>
            <h3 className="font-bold text-slate-900">Publish New Product</h3>
            <p className="text-xs text-slate-500 mt-0.5">List fresh crops with harvest details</p>
          </div>
          <PlusCircle className="w-6 h-6 text-green-700" />
        </Link>
        <Link
          to="/farmer/orders"
          className="agri-card p-5 hover:border-green-400 transition-colors flex items-center justify-between"
        >
          <div>
            <h3 className="font-bold text-slate-900">Manage Incoming Orders</h3>
            <p className="text-xs text-slate-500 mt-0.5">Accept, ship, and fulfill customer orders</p>
          </div>
          <ArrowRight className="w-5 h-5 text-green-700" />
        </Link>
        <Link
          to="/farmer/community"
          className="agri-card p-5 hover:border-green-400 transition-colors flex items-center justify-between"
        >
          <div>
            <h3 className="font-bold text-slate-900">Farmer Knowledge Community</h3>
            <p className="text-xs text-slate-500 mt-0.5">Ask questions and share crop insights</p>
          </div>
          <ArrowRight className="w-5 h-5 text-green-700" />
        </Link>
      </div>
    </div>
  )
}
