export function PrivacyPolicyPage() {
  return (
    <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
      <div className="agri-card p-8 space-y-4">
        <h1 className="font-display text-3xl font-bold text-slate-900">Privacy Policy</h1>
        <p className="text-sm text-slate-600 leading-relaxed">
          Smart Farmer Connect collects only the personal and farm details needed to verify genuine growers,
          fulfill direct customer orders, and power agricultural knowledge discussions.
        </p>
        <h2 className="font-display font-bold text-lg text-slate-900 pt-2">1. Verification Document Security</h2>
        <p className="text-sm text-slate-600 leading-relaxed">
          Identity verification documents submitted by farmers are stored in private access-controlled storage
          and are strictly accessible only to the submitting farmer and authorized platform administrators.
          They are never exposed publicly.
        </p>
        <h2 className="font-display font-bold text-lg text-slate-900 pt-2">2. Account &amp; Order Data</h2>
        <p className="text-sm text-slate-600 leading-relaxed">
          Passwords are stored exclusively using strong salted bcrypt hashing. Delivery addresses are shared
          only with the farmer fulfilling your order.
        </p>
      </div>
    </div>
  )
}

export function TermsPage() {
  return (
    <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
      <div className="agri-card p-8 space-y-4">
        <h1 className="font-display text-3xl font-bold text-slate-900">Terms and Conditions</h1>
        <p className="text-sm text-slate-600 leading-relaxed">
          By registering on Smart Farmer Connect, farmers and customers agree to uphold transparent pricing,
          accurate stock quantities, and respectful community communication.
        </p>
        <h2 className="font-display font-bold text-lg text-slate-900 pt-2">1. Farmer Listings</h2>
        <p className="text-sm text-slate-600 leading-relaxed">
          Only administrator-verified farmers may publish agricultural products. Misrepresentation of harvest
          quantities or identity documents may result in account suspension.
        </p>
        <h2 className="font-display font-bold text-lg text-slate-900 pt-2">2. Community Pesticide Advisory</h2>
        <p className="text-sm text-slate-600 leading-relaxed">
          Discussions under Pesticide Information reflect peer farmer experiences and do not substitute for
          qualified agricultural expert consultation or approved product label instructions.
        </p>
      </div>
    </div>
  )
}
