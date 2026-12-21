const STATUS_MAP = {
  available: 'bg-green-100 text-green-800 border-green-200',
  sold_out: 'bg-slate-100 text-slate-700 border-slate-200',
  pending: 'bg-amber-50 text-amber-800 border-amber-200',
  accepted: 'bg-blue-50 text-blue-800 border-blue-200',
  processing: 'bg-indigo-50 text-indigo-800 border-indigo-200',
  shipped: 'bg-cyan-50 text-cyan-800 border-cyan-200',
  delivered: 'bg-green-100 text-green-800 border-green-200',
  approved: 'bg-green-100 text-green-800 border-green-200',
  resolved: 'bg-green-100 text-green-800 border-green-200',
  reviewed: 'bg-blue-50 text-blue-800 border-blue-200',
  rejected: 'bg-red-50 text-red-700 border-red-200',
  cancelled: 'bg-rose-50 text-rose-700 border-rose-200',
  dismissed: 'bg-slate-100 text-slate-700 border-slate-200',
  not_submitted: 'bg-slate-100 text-slate-700 border-slate-200',
}

export default function StatusBadge({ status }) {
  const key = String(status || '').toLowerCase()
  const cls = STATUS_MAP[key] || 'bg-slate-100 text-slate-700 border-slate-200'
  const label = key.replace(/_/g, ' ').replace(/\b\w/g, (c) => c.toUpperCase())
  return (
    <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-semibold border ${cls}`}>
      {label}
    </span>
  )
}
