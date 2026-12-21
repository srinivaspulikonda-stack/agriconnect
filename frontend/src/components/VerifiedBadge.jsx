import { ShieldCheck, Clock, XCircle } from 'lucide-react'
import { useLanguage } from '../context/LanguageContext'

export default function VerifiedBadge({ isVerified, status, compact = false }) {
  const { t } = useLanguage()

  if (isVerified) {
    return (
      <span
        className={`inline-flex items-center gap-1 rounded-full bg-green-100 text-green-800 border border-green-200 font-semibold ${
          compact ? 'px-2 py-0.5 text-[11px]' : 'px-2.5 py-1 text-xs'
        }`}
      >
        <ShieldCheck className={compact ? 'w-3 h-3 text-green-700' : 'w-3.5 h-3.5 text-green-700'} />
        {t.common.verifiedFarmer}
      </span>
    )
  }

  if (status === 'rejected') {
    return (
      <span className="inline-flex items-center gap-1 rounded-full bg-red-50 text-red-700 border border-red-200 px-2.5 py-1 text-xs font-semibold">
        <XCircle className="w-3.5 h-3.5" />
        Rejected
      </span>
    )
  }

  return (
    <span className="inline-flex items-center gap-1 rounded-full bg-amber-50 text-amber-800 border border-amber-200 px-2.5 py-1 text-xs font-semibold">
      <Clock className="w-3.5 h-3.5" />
      {status === 'pending' ? 'Pending Review' : t.common.unverified}
    </span>
  )
}
