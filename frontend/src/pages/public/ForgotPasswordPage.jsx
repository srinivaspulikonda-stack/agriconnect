import { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { KeyRound, Mail, CheckCircle2 } from 'lucide-react'
import api, { getApiError } from '../../services/api'
import { useToast } from '../../context/ToastContext'

export default function ForgotPasswordPage() {
  const toast = useToast()
  const navigate = useNavigate()
  const [step, setStep] = useState('request') // request | reset
  const [email, setEmail] = useState('')
  const [devToken, setDevToken] = useState('')
  const [token, setToken] = useState('')
  const [newPassword, setNewPassword] = useState('')
  const [confirmPassword, setConfirmPassword] = useState('')
  const [loading, setLoading] = useState(false)

  const handleRequest = async (e) => {
    e.preventDefault()
    setLoading(true)
    try {
      const { data } = await api.post('/auth/forgot-password', { email: email.trim() })
      toast.success(data.message)
      if (data.dev_reset_token) {
        setDevToken(data.dev_reset_token)
        setToken(data.dev_reset_token)
      }
      setStep('reset')
    } catch (err) {
      toast.error(getApiError(err))
    } finally {
      setLoading(false)
    }
  }

  const handleReset = async (e) => {
    e.preventDefault()
    if (newPassword !== confirmPassword) {
      toast.error('Passwords do not match.')
      return
    }
    setLoading(true)
    try {
      const { data } = await api.post('/auth/reset-password', {
        token: token.trim(),
        new_password: newPassword,
        confirm_password: confirmPassword,
      })
      toast.success(data.message)
      navigate('/login')
    } catch (err) {
      toast.error(getApiError(err))
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="min-h-[75vh] flex items-center justify-center px-4 py-12">
      <div className="w-full max-w-md agri-card p-6 sm:p-8">
        <div className="text-center mb-6">
          <div className="w-12 h-12 rounded-2xl bg-green-100 text-green-700 flex items-center justify-center mx-auto mb-3">
            <KeyRound className="w-6 h-6" />
          </div>
          <h1 className="font-display text-2xl font-extrabold text-slate-900">Reset Password</h1>
          <p className="text-sm text-slate-600 mt-1">
            {step === 'request'
              ? 'Enter your registered email address to receive a password reset token.'
              : 'Enter the reset token and choose your new secure password.'}
          </p>
        </div>

        {step === 'request' ? (
          <form onSubmit={handleRequest} className="space-y-4">
            <div>
              <label className="block text-sm font-semibold text-slate-700 mb-1">Email Address</label>
              <div className="relative">
                <Mail className="w-4 h-4 text-slate-400 absolute left-3.5 top-3.5" />
                <input
                  type="email"
                  required
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                  className="w-full pl-10 pr-3.5 py-2.5 rounded-xl border border-slate-300 focus:ring-2 focus:ring-green-600 focus:outline-none text-sm"
                  placeholder="you@example.com"
                />
              </div>
            </div>
            <button
              type="submit"
              disabled={loading}
              className="w-full py-3 rounded-xl bg-green-700 hover:bg-green-800 text-white font-semibold text-sm"
            >
              {loading ? 'Sending...' : 'Request Reset Token'}
            </button>
          </form>
        ) : (
          <form onSubmit={handleReset} className="space-y-4">
            {devToken && (
              <div className="p-3 rounded-xl bg-green-50 border border-green-200 text-xs text-green-900">
                <p className="font-bold flex items-center gap-1 mb-1">
                  <CheckCircle2 className="w-4 h-4" />
                  Development Reset Token Issued
                </p>
                <p className="break-all font-mono">{devToken}</p>
              </div>
            )}
            <div>
              <label className="block text-sm font-semibold text-slate-700 mb-1">Reset Token</label>
              <input
                type="text"
                required
                value={token}
                onChange={(e) => setToken(e.target.value)}
                className="w-full px-3.5 py-2.5 rounded-xl border border-slate-300 focus:ring-2 focus:ring-green-600 focus:outline-none text-sm font-mono"
                placeholder="Paste reset token"
              />
            </div>
            <div>
              <label className="block text-sm font-semibold text-slate-700 mb-1">New Password</label>
              <input
                type="password"
                required
                minLength={8}
                value={newPassword}
                onChange={(e) => setNewPassword(e.target.value)}
                className="w-full px-3.5 py-2.5 rounded-xl border border-slate-300 focus:ring-2 focus:ring-green-600 focus:outline-none text-sm"
                placeholder="Min 8 chars, Aa1"
              />
            </div>
            <div>
              <label className="block text-sm font-semibold text-slate-700 mb-1">Confirm New Password</label>
              <input
                type="password"
                required
                minLength={8}
                value={confirmPassword}
                onChange={(e) => setConfirmPassword(e.target.value)}
                className="w-full px-3.5 py-2.5 rounded-xl border border-slate-300 focus:ring-2 focus:ring-green-600 focus:outline-none text-sm"
              />
            </div>
            <button
              type="submit"
              disabled={loading}
              className="w-full py-3 rounded-xl bg-green-700 hover:bg-green-800 text-white font-semibold text-sm"
            >
              {loading ? 'Updating Password...' : 'Reset Password'}
            </button>
          </form>
        )}

        <div className="text-center mt-5">
          <Link to="/login" className="text-sm font-semibold text-green-700 hover:underline">
            Back to Login
          </Link>
        </div>
      </div>
    </div>
  )
}
