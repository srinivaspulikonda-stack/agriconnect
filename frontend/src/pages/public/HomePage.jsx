import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import {
  ShieldCheck,
  Store,
  Users,
  ShoppingBag,
  MessageSquare,
  Sprout,
  ArrowRight,
  MapPin,
  Star,
  UserCheck,
  ClipboardCheck,
  PackageCheck,
} from 'lucide-react'
import api from '../../services/api'
import { useLanguage } from '../../context/LanguageContext'
import ProductCard from '../../components/ProductCard'
import VerifiedBadge from '../../components/VerifiedBadge'
import LoadingSpinner from '../../components/LoadingSpinner'
import heroFarmImg from '../../assets/hero-farm.jpg'

export default function HomePage() {
  const { t } = useLanguage()
  const [stats, setStats] = useState({
    registered_farmers: 0,
    verified_farmers: 0,
    available_products: 0,
    registered_customers: 0,
    completed_orders: 0,
  })
  const [featuredProducts, setFeaturedProducts] = useState([])
  const [verifiedFarmers, setVerifiedFarmers] = useState([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    let active = true
    const loadHomeData = async () => {
      try {
        const [statsRes, prodRes, farmerRes] = await Promise.all([
          api.get('/public/stats'),
          api.get('/products', { params: { page: 1, page_size: 4, availability_status: 'available' } }),
          api.get('/farmers/public', { params: { limit: 4 } }),
        ])
        if (active) {
          setStats(statsRes.data)
          setFeaturedProducts(prodRes.data.items || [])
          setVerifiedFarmers(farmerRes.data || [])
        }
      } catch {
        // Gracefully leave empty states if backend momentarily unreachable
      } finally {
        if (active) setLoading(false)
      }
    }
    loadHomeData()
    return () => {
      active = false
    }
  }, [])

  const steps = [
    {
      icon: UserCheck,
      title: t.howItWorks.step1Title,
      desc: t.howItWorks.step1Desc,
    },
    {
      icon: ClipboardCheck,
      title: t.howItWorks.step2Title,
      desc: t.howItWorks.step2Desc,
    },
    {
      icon: PackageCheck,
      title: t.howItWorks.step3Title,
      desc: t.howItWorks.step3Desc,
    },
  ]

  const features = [
    { icon: ShieldCheck, title: t.features.verifiedFarmers, desc: t.features.verifiedFarmersDesc },
    { icon: Store, title: t.features.directMarketplace, desc: t.features.directMarketplaceDesc },
    { icon: Users, title: t.features.knowledgeSharing, desc: t.features.knowledgeSharingDesc },
    { icon: ShoppingBag, title: t.features.secureOrders, desc: t.features.secureOrdersDesc },
    { icon: MessageSquare, title: t.features.directCommunication, desc: t.features.directCommunicationDesc },
  ]

  return (
    <div>
      {/* Hero Section */}
      <section className="agri-gradient text-white relative overflow-hidden">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-10 sm:py-16 lg:py-20 relative z-10">
          <div className="grid grid-cols-1 lg:grid-cols-12 gap-8 lg:gap-10 items-center">
            <div className="lg:col-span-7">
              <span className="inline-flex items-center gap-2 px-3 py-1.5 rounded-full bg-white/15 border border-white/25 text-xs sm:text-sm font-semibold text-green-50 mb-4 sm:mb-6">
                <Sprout className="w-4 h-4 text-green-200 shrink-0" />
                {t.hero.badge}
              </span>
              <h1 className="font-display text-3xl sm:text-4xl lg:text-5xl font-extrabold tracking-tight leading-tight mb-4 sm:mb-6">
                {t.hero.title}
              </h1>
              <p className="text-sm sm:text-lg lg:text-xl text-green-50/95 leading-relaxed mb-6 sm:mb-8">
                {t.hero.description}
              </p>
              <div className="flex flex-col sm:flex-row sm:flex-wrap items-stretch sm:items-center gap-3 sm:gap-4">
                <Link
                  to="/marketplace"
                  className="w-full sm:w-auto inline-flex items-center justify-center gap-2 px-6 py-3.5 rounded-xl bg-white text-green-800 hover:bg-green-50 font-bold text-sm sm:text-base shadow-lg transition-colors"
                >
                  {t.hero.exploreProducts}
                  <ArrowRight className="w-5 h-5" />
                </Link>
                <Link
                  to="/register?role=farmer"
                  className="w-full sm:w-auto inline-flex items-center justify-center gap-2 px-6 py-3.5 rounded-xl bg-green-900/40 hover:bg-green-900/60 border border-white/40 text-white font-bold text-sm sm:text-base transition-colors"
                >
                  {t.hero.joinFarmer}
                </Link>
              </div>
            </div>

            <div className="lg:col-span-5">
              <div className="relative rounded-2xl overflow-hidden border-2 border-white/25 shadow-2xl bg-green-950/30">
                <img
                  src={heroFarmImg}
                  alt="Smiling verified farmer holding a basket of freshly harvested produce"
                  className="w-full aspect-[16/10] lg:aspect-auto lg:h-[360px] object-cover object-[center_18%]"
                />
                <div className="bg-slate-900/85 backdrop-blur-md border-t border-white/15 px-3 py-2 sm:px-4 sm:py-2.5 sm:absolute sm:bottom-3 sm:left-3 sm:right-3 sm:rounded-xl sm:border flex items-center justify-between gap-2">
                  <div className="flex items-center gap-2 min-w-0">
                    <ShieldCheck className="w-4 h-4 sm:w-5 sm:h-5 text-green-400 shrink-0" />
                    <span className="text-xs sm:text-sm font-semibold text-white truncate">
                      {stats.verified_farmers} Verified Growers • Fresh Harvest
                    </span>
                  </div>
                  <span className="text-[10px] sm:text-[11px] font-bold px-2.5 py-0.5 rounded-full bg-green-600 text-white shrink-0 whitespace-nowrap">
                    Direct Trade
                  </span>
                </div>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* Features */}
      <section className="py-16 bg-white border-b border-slate-200">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="text-center max-w-2xl mx-auto mb-12">
            <h2 className="font-display text-2xl sm:text-3xl font-bold text-slate-900 mb-3">
              {t.features.title}
            </h2>
            <p className="text-slate-600">{t.features.subtitle}</p>
          </div>
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-6">
            {features.map((feat, idx) => {
              const Icon = feat.icon
              return (
                <div key={idx} className="agri-card p-6 hover:shadow-md transition-shadow">
                  <div className="w-11 h-11 rounded-xl bg-green-100 text-green-800 flex items-center justify-center mb-4">
                    <Icon className="w-6 h-6" />
                  </div>
                  <h3 className="font-display font-bold text-lg text-slate-900 mb-2">{feat.title}</h3>
                  <p className="text-sm text-slate-600 leading-relaxed">{feat.desc}</p>
                </div>
              )
            })}
          </div>
        </div>
      </section>

      {/* Featured Products */}
      <section className="py-16 bg-[#F8FAF7]">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex flex-col sm:flex-row sm:items-end justify-between gap-4 mb-10">
            <div>
              <h2 className="font-display text-2xl sm:text-3xl font-bold text-slate-900 mb-2">
                {t.home.featuredProducts}
              </h2>
              <p className="text-slate-600">{t.home.featuredSubtitle}</p>
            </div>
            <Link
              to="/marketplace"
              className="inline-flex items-center gap-1.5 text-sm font-bold text-green-700 hover:text-green-800"
            >
              {t.home.viewAllProducts}
              <ArrowRight className="w-4 h-4" />
            </Link>
          </div>

          {loading ? (
            <LoadingSpinner label={t.common.loading} />
          ) : featuredProducts.length === 0 ? (
            <div className="agri-card p-10 text-center text-slate-600">{t.home.noProductsYet}</div>
          ) : (
            <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-6">
              {featuredProducts.map((product) => (
                <ProductCard key={product.id} product={product} />
              ))}
            </div>
          )}
        </div>
      </section>

      {/* Verified Farmers Section */}
      <section className="py-16 bg-white border-t border-b border-slate-200">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="text-center max-w-2xl mx-auto mb-10">
            <h2 className="font-display text-2xl sm:text-3xl font-bold text-slate-900 mb-2">
              {t.home.verifiedFarmersTitle}
            </h2>
            <p className="text-slate-600">{t.home.verifiedFarmersSubtitle}</p>
          </div>

          {loading ? (
            <LoadingSpinner label={t.common.loading} />
          ) : verifiedFarmers.length === 0 ? (
            <div className="agri-card p-10 text-center text-slate-600">{t.home.noFarmersYet}</div>
          ) : (
            <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-6">
              {verifiedFarmers.map((farmer) => (
                <div key={farmer.user_id} className="agri-card p-5 flex flex-col">
                  <div className="flex items-center gap-3 mb-3">
                    {farmer.profile_image_url ? (
                      <img
                        src={farmer.profile_image_url}
                        alt={farmer.full_name}
                        className="w-12 h-12 rounded-full object-cover border border-green-200"
                      />
                    ) : (
                      <div className="w-12 h-12 rounded-full bg-green-100 text-green-800 font-bold flex items-center justify-center text-lg">
                        {farmer.full_name.charAt(0)}
                      </div>
                    )}
                    <div className="min-w-0">
                      <h3 className="font-display font-bold text-slate-900 truncate">
                        {farmer.full_name}
                      </h3>
                      <VerifiedBadge isVerified={farmer.is_verified} compact />
                    </div>
                  </div>
                  <div className="flex items-center gap-1.5 text-xs text-slate-600 mb-2">
                    <MapPin className="w-3.5 h-3.5 text-green-700 shrink-0" />
                    <span className="truncate">
                      {farmer.village}, {farmer.district}, {farmer.state}
                    </span>
                  </div>
                  <div className="flex items-center justify-between text-xs text-slate-600 mt-auto pt-3 border-t border-slate-100">
                    <span className="inline-flex items-center gap-1 font-semibold text-amber-600">
                      <Star className="w-3.5 h-3.5 fill-amber-400 text-amber-500" />
                      {Number(farmer.average_rating || 0).toFixed(1)} ({farmer.total_reviews})
                    </span>
                    <Link
                      to={`/marketplace?farmer_id=${farmer.user_id}`}
                      className="font-semibold text-green-700 hover:underline"
                    >
                      {farmer.available_products_count} Products →
                    </Link>
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>
      </section>

      {/* Live Database Statistics Section */}
      <section className="py-16 agri-gradient text-white">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="text-center max-w-2xl mx-auto mb-10">
            <h2 className="font-display text-2xl sm:text-3xl font-bold mb-2">{t.home.statsTitle}</h2>
            <p className="text-green-100">{t.home.statsSubtitle}</p>
          </div>
          <div className="grid grid-cols-2 lg:grid-cols-4 gap-6">
            {[
              { label: t.home.statRegisteredFarmers, value: stats.registered_farmers },
              { label: t.home.statAvailableProducts, value: stats.available_products },
              { label: t.home.statRegisteredCustomers, value: stats.registered_customers },
              { label: t.home.statCompletedOrders, value: stats.completed_orders },
            ].map((item, idx) => (
              <div
                key={idx}
                className="rounded-2xl bg-white/10 backdrop-blur border border-white/20 p-6 text-center"
              >
                <p className="font-display text-3xl sm:text-4xl font-extrabold mb-1">{item.value}</p>
                <p className="text-xs sm:text-sm text-green-100 font-medium">{item.label}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* How It Works */}
      <section className="py-16 bg-white border-t border-slate-200">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="text-center max-w-2xl mx-auto mb-12">
            <h2 className="font-display text-2xl sm:text-3xl font-bold text-slate-900 mb-3">
              {t.howItWorks.title}
            </h2>
            <p className="text-slate-600">{t.howItWorks.subtitle}</p>
          </div>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
            {steps.map((step, idx) => {
              const Icon = step.icon
              return (
                <div
                  key={idx}
                  className="p-6 rounded-2xl bg-[#F8FAF7] border border-green-100 hover:border-green-300 transition-colors"
                >
                  <div className="w-12 h-12 rounded-xl bg-green-700 text-white flex items-center justify-center mb-4 shadow-sm">
                    <Icon className="w-6 h-6" />
                  </div>
                  <h3 className="font-display font-bold text-lg text-slate-900 mb-2">{step.title}</h3>
                  <p className="text-sm text-slate-600 leading-relaxed">{step.desc}</p>
                </div>
              )
            })}
          </div>
        </div>
      </section>
    </div>
  )
}
