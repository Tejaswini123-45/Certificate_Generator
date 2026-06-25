import { useState } from 'react'
import { Link } from 'react-router-dom'
import { certificateAPI } from '../services/api'
import toast from 'react-hot-toast'
import { Mail, Send, CheckCircle } from 'lucide-react'

export default function ParticipantClaim() {
  const [email, setEmail] = useState('')
  const [eventId, setEventId] = useState('')
  const [loading, setLoading] = useState(false)
  const [emailSent, setEmailSent] = useState(false)

  const handleClaim = async (e) => {
    e.preventDefault()
    setLoading(true)

    try {
      await certificateAPI.claim({ email, event_id: eventId })
      setEmailSent(true)
      toast.success('Verification email sent! Check your inbox.')
    } catch (error) {
      const message = error.response?.data?.detail || 'Failed to send email'
      toast.error(message)
    } finally {
      setLoading(false)
    }
  }

  if (emailSent) {
    return (
      <div className="min-h-screen flex items-center justify-center px-4">
        <div className="max-w-md w-full">
          <div className="card text-center">
            <div className="bg-green-500/20 w-20 h-20 rounded-full flex items-center justify-center mx-auto mb-6">
              <CheckCircle className="text-green-400" size={40} />
            </div>
            <h2 className="text-3xl font-bold mb-4">Check Your Email!</h2>
            <p className="text-purple-200 mb-6">
              We've sent a verification link to <strong>{email}</strong>
            </p>
            <p className="text-sm text-purple-300 mb-6">
              The link will expire in 15 minutes. Click it to claim your certificate.
            </p>
            <button
              onClick={() => setEmailSent(false)}
              className="btn-secondary"
            >
              Send Another Email
            </button>
          </div>
        </div>
      </div>
    )
  }

  return (
    <div className="min-h-screen flex items-center justify-center px-4">
      <div className="max-w-md w-full">
        <div className="text-center mb-8">
          <Link to="/" className="inline-block">
            <h1 className="text-4xl font-bold mb-2 bg-gradient-to-r from-purple-200 to-accent bg-clip-text text-transparent">
              CertFlow AI
            </h1>
          </Link>
          <p className="text-purple-200">Claim Your Certificate</p>
        </div>

        <div className="card">
          <div className="text-center mb-6">
            <div className="bg-accent/20 w-16 h-16 rounded-full flex items-center justify-center mx-auto mb-4">
              <Mail className="text-accent" size={32} />
            </div>
            <h2 className="text-2xl font-semibold">Enter Your Details</h2>
            <p className="text-purple-300 text-sm mt-1">
              We'll send you a verification email
            </p>
          </div>

          <form onSubmit={handleClaim} className="space-y-4">
            <div>
              <label className="block text-sm font-medium mb-2">Email Address</label>
              <input
                type="email"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                className="input"
                placeholder="your.email@example.com"
                required
              />
              <p className="text-xs text-purple-300 mt-1">
                Use the email you registered with
              </p>
            </div>

            <div>
              <label className="block text-sm font-medium mb-2">Event ID</label>
              <input
                type="text"
                value={eventId}
                onChange={(e) => setEventId(e.target.value)}
                className="input"
                placeholder="Enter event ID"
                required
              />
              <p className="text-xs text-purple-300 mt-1">
                Provided by event organizer
              </p>
            </div>

            <button
              type="submit"
              disabled={loading}
              className="btn-primary w-full flex items-center justify-center gap-2"
            >
              {loading ? 'Sending...' : (
                <>
                  <Send size={20} />
                  Send Verification Email
                </>
              )}
            </button>
          </form>

          <div className="mt-6 text-center">
            <Link to="/" className="text-accent hover:text-accent/80 text-sm">
              ← Back to Home
            </Link>
          </div>
        </div>
      </div>
    </div>
  )
}
