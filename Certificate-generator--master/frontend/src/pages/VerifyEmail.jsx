import { useState, useEffect } from 'react'
import { useSearchParams, Link } from 'react-router-dom'
import { certificateAPI } from '../services/api'
import toast from 'react-hot-toast'
import { Download, CheckCircle, XCircle } from 'lucide-react'

export default function VerifyEmail() {
  const [searchParams] = useSearchParams()
  const token = searchParams.get('token')
  
  const [displayName, setDisplayName] = useState('')
  const [loading, setLoading] = useState(false)
  const [certificateUrl, setCertificateUrl] = useState(null)
  const [error, setError] = useState(null)

  const handleVerify = async (e) => {
    e.preventDefault()
    setLoading(true)
    setError(null)

    try {
      const response = await certificateAPI.verify(token, displayName)
      
      // Create blob URL for download
      const blob = new Blob([response.data], { type: 'image/png' })
      const url = window.URL.createObjectURL(blob)
      setCertificateUrl(url)
      
      toast.success('Certificate generated successfully!')
    } catch (error) {
      const message = error.response?.data?.detail || 'Verification failed'
      setError(message)
      toast.error(message)
    } finally {
      setLoading(false)
    }
  }

  const handleDownload = () => {
    const link = document.createElement('a')
    link.href = certificateUrl
    link.download = `certificate_${displayName.replace(/\s+/g, '_')}.png`
    document.body.appendChild(link)
    link.click()
    document.body.removeChild(link)
  }

  if (!token) {
    return (
      <div className="min-h-screen flex items-center justify-center px-4">
        <div className="card max-w-md text-center">
          <XCircle className="text-red-400 mx-auto mb-4" size={48} />
          <h2 className="text-2xl font-bold mb-2">Invalid Link</h2>
          <p className="text-purple-200 mb-6">
            This verification link is invalid or incomplete.
          </p>
          <Link to="/claim" className="btn-primary">
            Request New Link
          </Link>
        </div>
      </div>
    )
  }

  if (certificateUrl) {
    return (
      <div className="min-h-screen flex items-center justify-center px-4">
        <div className="max-w-2xl w-full">
          <div className="card text-center">
            <div className="bg-green-500/20 w-20 h-20 rounded-full flex items-center justify-center mx-auto mb-6">
              <CheckCircle className="text-green-400" size={40} />
            </div>
            <h2 className="text-3xl font-bold mb-4">Congratulations!</h2>
            <p className="text-purple-200 mb-6">
              Your certificate has been generated successfully.
            </p>
            
            <div className="bg-purple-900/30 rounded-lg p-4 mb-6">
              <img 
                src={certificateUrl} 
                alt="Certificate" 
                className="w-full rounded-lg shadow-lg"
              />
            </div>

            <button
              onClick={handleDownload}
              className="btn-primary flex items-center justify-center gap-2 mx-auto"
            >
              <Download size={20} />
              Download Certificate
            </button>

            <p className="text-sm text-purple-300 mt-6">
              This certificate has been marked as claimed. You cannot claim it again.
            </p>
          </div>
        </div>
      </div>
    )
  }

  return (
    <div className="min-h-screen flex items-center justify-center px-4">
      <div className="max-w-md w-full">
        <div className="card">
          <div className="text-center mb-6">
            <h2 className="text-2xl font-semibold mb-2">Verify Your Email</h2>
            <p className="text-purple-300 text-sm">
              Enter your preferred display name for the certificate
            </p>
          </div>

          {error && (
            <div className="bg-red-500/20 border border-red-500/50 rounded-lg p-4 mb-4">
              <p className="text-red-200 text-sm">{error}</p>
            </div>
          )}

          <form onSubmit={handleVerify} className="space-y-4">
            <div>
              <label className="block text-sm font-medium mb-2">
                Display Name
              </label>
              <input
                type="text"
                value={displayName}
                onChange={(e) => setDisplayName(e.target.value)}
                className="input"
                placeholder="John Doe"
                required
                minLength={2}
              />
              <p className="text-xs text-purple-300 mt-1">
                This name will appear on your certificate
              </p>
            </div>

            <button
              type="submit"
              disabled={loading}
              className="btn-primary w-full"
            >
              {loading ? 'Generating...' : 'Generate Certificate'}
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
