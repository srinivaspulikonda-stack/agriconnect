import { Link } from 'react-router-dom'
import { MapPin, Sprout, ArrowRight } from 'lucide-react'
import VerifiedBadge from './VerifiedBadge'
import { useLanguage } from '../context/LanguageContext'

export default function ProductCard({ product }) {
  const { t } = useLanguage()
  const isSoldOut = product.availability_status === 'sold_out' || Number(product.available_quantity) <= 0

  return (
    <div className="agri-card overflow-hidden flex flex-col hover:shadow-md transition-shadow group">
      <div className="relative h-48 bg-green-50 overflow-hidden">
        {product.image_url ? (
          <img
            src={product.image_url}
            alt={product.name}
            className="w-full h-full object-cover group-hover:scale-105 transition-transform duration-300"
          />
        ) : (
          <div className="w-full h-full flex flex-col items-center justify-center text-green-700/60 bg-gradient-to-br from-green-50 to-emerald-100">
            <Sprout className="w-12 h-12 mb-1" />
            <span className="text-xs font-medium">{product.category_name}</span>
          </div>
        )}
        <span className="absolute top-3 left-3 px-2.5 py-1 rounded-full text-xs font-semibold bg-white/95 text-green-800 shadow-sm">
          {product.category_name}
        </span>
        <span
          className={`absolute top-3 right-3 px-2.5 py-1 rounded-full text-xs font-semibold shadow-sm ${
            isSoldOut ? 'bg-slate-800/90 text-white' : 'bg-green-700 text-white'
          }`}
        >
          {isSoldOut ? t.common.soldOut : t.common.available}
        </span>
      </div>

      <div className="p-4 flex-1 flex flex-col">
        <div className="flex items-start justify-between gap-2 mb-1.5">
          <h3 className="font-display font-bold text-base text-slate-900 line-clamp-1">
            {product.name}
          </h3>
        </div>

        <div className="flex items-baseline gap-1.5 mb-2">
          <span className="text-xl font-bold text-green-700">₹{Number(product.price).toFixed(2)}</span>
          <span className="text-xs text-slate-500">{product.price_unit}</span>
        </div>

        <p className="text-xs text-slate-600 mb-3">
          Stock:{' '}
          <span className="font-semibold text-slate-800">
            {Number(product.available_quantity)} {product.quantity_unit}
          </span>
        </p>

        <div className="pt-3 border-t border-slate-100 mt-auto space-y-2">
          <div className="flex items-center justify-between gap-2">
            <span className="text-xs font-semibold text-slate-800 truncate">
              {product.farmer?.full_name}
            </span>
            <VerifiedBadge isVerified={product.farmer?.is_verified} compact />
          </div>
          <div className="flex items-center gap-1 text-xs text-slate-500">
            <MapPin className="w-3.5 h-3.5 text-green-700 shrink-0" />
            <span className="truncate">{product.product_location}</span>
          </div>

          <Link
            to={`/marketplace/${product.id}`}
            className="mt-2 w-full inline-flex items-center justify-center gap-1.5 py-2.5 px-4 rounded-xl bg-green-700 hover:bg-green-800 text-white text-sm font-semibold transition-colors"
          >
            {t.common.viewDetails}
            <ArrowRight className="w-4 h-4" />
          </Link>
        </div>
      </div>
    </div>
  )
}
