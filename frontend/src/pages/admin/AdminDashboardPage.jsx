import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import {
  Users,
  ShieldCheck,
  Clock,
  ShoppingBag,
  Package,
  Truck,
  CheckCircle2,
  Flag,
  ArrowRight,
} from 'lucide-react'
import api from '../../services/api'
import LoadingSpinner from '../../components/LoadingSpinner'

export default function AdminDashboardPage() {
  const [stats, setStats] = useState(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    api
      .get('/admin/stats')
      .then((res) => setStats(res.data))
      .catch(() => {})
      .finally(() => setLoading(false))
  }, [])

  if (loading) return <LoadingSpinner label="Loading platform telemetry..." />

  const cards = [
    { label: 'Total Farmers', value: stats?.total_farmers ?? 0, icon: Users, color: 'bg-green-100 text-green-800', to: '/admin/farmers' },
    { label: 'Verified Farmers', value: stats?.verified_farmers ?? 0, icon: ShieldCheck, color: 'bg-emerald-100 text-emerald-800', to: '/admin/farmers' },
    { label: 'Pending Verifications', value: stats?.pending_verifications ?? 0, icon: Clock, color: 'bg-amber-100 text-amber-800', to: '/admin/verifications' },
    { label: 'Total Customers', value: stats?.total_customers ?? 0, icon: ShoppingBag, color: 'bg-blue-100 text-blue-800', to: '/admin/customers' },
    { label: 'Total Products', value: stats?.total_products ?? 0, icon: Package, color: 'bg-teal-100 text-teal-800', to: '/admin/products' },
    { label: 'Total Orders', value: stats?.total_orders ?? 0, icon: Truck, color: 'bg-indigo-100 text-indigo-800', to: '/admin/orders' },
    { label: 'Completed Orders', value: stats?.completed_orders ?? 0, icon: CheckCircle2, color: 'bg-green-100 text-green-700', to: '/admin/orders' },
    { label: 'Reported Community Posts', value: stats?.reported_posts ?? 0, icon: Flag, color: 'bg-rose-100 text-rose-800', to: '/admin/complaints' },
  ]

  return (
    <div className="space-y-6">
      <div>
        <h2 className="font-display text-2xl font-bold text-slate-900">Administrator Control Center</h2>
        <p className="text-sm text-slate-600">Monitor farmer verifications, marketplace health, orders, and community safety.</p>
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-5">
        {cards.map((c, idx) => {
          const Icon = c.icon
          return (
            <Link key={idx} to={c.to} className="agri-card p-5 hover:border-green-400 transition-colors flex items-center justify-between gap-3">
              <div>
                <p className="text-xs font-semibold text-slate-500 uppercase">{c.label}</p>
                <p className="font-display text-3xl font-extrabold text-slate-900 mt-1">{c.value}</p>
              </div>
              <div className={`w-12 h-12 rounded-2xl flex items-center justify-center shrink-0 ${c.color}`}>
                <Icon className="w-6 h-6" />
              </div>
            </Link>
          )
        })}
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        <Link to="/admin/verifications" className="agri-card p-5 hover:border-green-400 flex items-center justify-between">
          <div>
            <h3 className="font-bold text-slate-900">Review Pending Verifications ({stats?.pending_verifications ?? 0})</h3>
            <p className="text-xs text-slate-500">Approve genuine farmers or request document corrections</p>
          </div>
          <ArrowRight className="w-5 h-5 text-green-700" />
        </Link>
        <Link to="/admin/complaints" className="agri-card p-5 hover:border-green-400 flex items-center justify-between">
          <div>
            <h3 className="font-bold text-slate-900">Resolve Pending Complaints ({stats?.pending_reports ?? 0})</h3>
            <p className="text-xs text-slate-500">Review reported community posts, products, and reviews</p>
          </div>
          <ArrowRight className="w-5 h-5 text-green-700" />
        </Link>
      </div>
    </div>
  )
}
