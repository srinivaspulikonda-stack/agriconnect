import { ShieldCheck, Sprout, Users, Handshake } from 'lucide-react'
import { Link } from 'react-router-dom'

export default function AboutPage() {
  return (
    <div className="max-w-5xl mx-auto px-4 sm:px-6 lg:px-8 py-12 space-y-10">
      <div className="agri-card p-8 sm:p-10 bg-gradient-to-br from-white to-green-50">
        <span className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-green-100 text-green-800 text-xs font-bold mb-4">
          <Sprout className="w-4 h-4" />
          Our Mission
        </span>
        <h1 className="font-display text-3xl sm:text-4xl font-extrabold text-slate-900 mb-4">
          Empowering Farmers Through Verified Direct Commerce &amp; Shared Knowledge
        </h1>
        <p className="text-slate-600 leading-relaxed text-base sm:text-lg">
          Smart Farmer Connect eliminates multi-tier intermediaries between agricultural growers and
          households. Every farmer completes administrator identity and farm verification before selling,
          while our open Farmer Community helps growers solve crop disease, irrigation, fertilizer, and
          cultivation challenges together.
        </p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        <div className="agri-card p-6">
          <ShieldCheck className="w-8 h-8 text-green-700 mb-3" />
          <h2 className="font-display font-bold text-lg mb-2">Verified Trust</h2>
          <p className="text-sm text-slate-600">
            Identity documents are securely reviewed by platform administrators and never publicly exposed.
          </p>
        </div>
        <div className="agri-card p-6">
          <Handshake className="w-8 h-8 text-green-700 mb-3" />
          <h2 className="font-display font-bold text-lg mb-2">Fair Farm-Gate Value</h2>
          <p className="text-sm text-slate-600">
            Farmers set transparent prices and manage stock directly while customers receive freshly harvested crops.
          </p>
        </div>
        <div className="agri-card p-6">
          <Users className="w-8 h-8 text-green-700 mb-3" />
          <h2 className="font-display font-bold text-lg mb-2">Peer Knowledge Network</h2>
          <p className="text-sm text-slate-600">
            Bilingual English &amp; Telugu experience with a collaborative farmer community for crop guidance.
          </p>
        </div>
      </div>

      <div className="text-center">
        <Link
          to="/marketplace"
          className="inline-flex items-center px-6 py-3 rounded-xl bg-green-700 hover:bg-green-800 text-white font-semibold"
        >
          Explore Verified Produce
        </Link>
      </div>
    </div>
  )
}
