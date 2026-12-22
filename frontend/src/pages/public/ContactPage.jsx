import { useState } from 'react'
import { Mail, MapPin, Phone, Send } from 'lucide-react'
import api, { getApiError } from '../../services/api'
import { useToast } from '../../context/ToastContext'

export default function ContactPage() {
  const toast = useToast()
  const [form, setForm] = useState({ full_name: '', email: '', subject: '', message: '' })
  const [submitting, setSubmitting] = useState(false)

  const handleSubmit = async (e) => {
    e.preventDefault()
    setSubmitting(true)
    try {
      const { data } = await api.post('/public/contact', form)
      toast.success(data.message)
      setForm({ full_name: '', email: '', subject: '', message: '' })
    } catch (err) {
      toast.error(getApiError(err))
    } finally {
      setSubmitting(false)
    }
  }

  return (
    <div className="max-w-5xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
      <div className="grid grid-cols-1 lg:grid-cols-5 gap-8">
        <div className="lg:col-span-2 space-y-6">
          <div>
            <h1 className="font-display text-3xl font-extrabold text-slate-900 mb-3">Contact Us</h1>
            <p className="text-slate-600 text-sm leading-relaxed">
              Have questions about farmer verification, orders, or platform support? Send a message directly
              to our administration team.
            </p>
          </div>
          <div className="agri-card p-6 space-y-4 text-sm">
            <div className="flex items-start gap-3">
              <MapPin className="w-5 h-5 text-green-700 shrink-0 mt-0.5" />
              <div>
                <p className="font-semibold text-slate-900">Office Location</p>
                <p className="text-slate-600">Agri Innovation Hub, Guntur &amp; Hyderabad, India</p>
              </div>
            </div>
            <div className="flex items-start gap-3">
              <Mail className="w-5 h-5 text-green-700 shrink-0 mt-0.5" />
              <div>
                <p className="font-semibold text-slate-900">Support &amp; Complaints Email</p>
                <a
                  href="mailto:srinivaspulikonda7997@gmail.com"
                  className="text-green-700 font-medium hover:underline break-all"
                >
                  srinivaspulikonda7997@gmail.com
                </a>
              </div>
            </div>
            <div className="flex items-start gap-3">
              <Phone className="w-5 h-5 text-green-700 shrink-0 mt-0.5" />
              <div>
                <p className="font-semibold text-slate-900">Toll-Free / Complaints Helpline</p>
                <a
                  href="tel:+917680925216"
                  className="text-green-700 font-medium hover:underline"
                >
                  +91 7680925216
                </a>
              </div>
            </div>
          </div>
        </div>

        <div className="lg:col-span-3 agri-card p-6 sm:p-8">
          <form onSubmit={handleSubmit} className="space-y-4">
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
              <div>
                <label className="block text-sm font-semibold text-slate-700 mb-1">Full Name</label>
                <input
                  type="text"
                  required
                  minLength={2}
                  value={form.full_name}
                  onChange={(e) => setForm({ ...form, full_name: e.target.value })}
                  className="w-full px-3.5 py-2.5 rounded-xl border border-slate-300 focus:ring-2 focus:ring-green-600 focus:outline-none text-sm"
                  placeholder="Enter your name"
                />
              </div>
              <div>
                <label className="block text-sm font-semibold text-slate-700 mb-1">Email Address</label>
                <input
                  type="email"
                  required
                  value={form.email}
                  onChange={(e) => setForm({ ...form, email: e.target.value })}
                  className="w-full px-3.5 py-2.5 rounded-xl border border-slate-300 focus:ring-2 focus:ring-green-600 focus:outline-none text-sm"
                  placeholder="you@example.com"
                />
              </div>
            </div>
            <div>
              <label className="block text-sm font-semibold text-slate-700 mb-1">Subject</label>
              <input
                type="text"
                required
                minLength={3}
                value={form.subject}
                onChange={(e) => setForm({ ...form, subject: e.target.value })}
                className="w-full px-3.5 py-2.5 rounded-xl border border-slate-300 focus:ring-2 focus:ring-green-600 focus:outline-none text-sm"
                placeholder="How can we help?"
              />
            </div>
            <div>
              <label className="block text-sm font-semibold text-slate-700 mb-1">Message</label>
              <textarea
                rows={5}
                required
                minLength={10}
                value={form.message}
                onChange={(e) => setForm({ ...form, message: e.target.value })}
                className="w-full px-3.5 py-2.5 rounded-xl border border-slate-300 focus:ring-2 focus:ring-green-600 focus:outline-none text-sm"
                placeholder="Write your question or feedback..."
              />
            </div>
            <button
              type="submit"
              disabled={submitting}
              className="inline-flex items-center justify-center gap-2 px-6 py-3 rounded-xl bg-green-700 hover:bg-green-800 disabled:opacity-60 text-white font-semibold text-sm transition-colors"
            >
              <Send className="w-4 h-4" />
              {submitting ? 'Sending...' : 'Send Message'}
            </button>
          </form>
        </div>
      </div>
    </div>
  )
}
