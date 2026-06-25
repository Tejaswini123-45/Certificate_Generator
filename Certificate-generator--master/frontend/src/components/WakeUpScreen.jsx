import { useEffect, useState } from 'react'
import axios from 'axios'

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000/api'
const HEALTH_URL = API_URL.replace('/api', '/health')

export default function WakeUpScreen({ children }) {
  const [status, setStatus] = useState('checking') // checking | ready | slow

  useEffect(() => {
    let attempts = 0
    const maxAttempts = 20 // 60 seconds total

    const check = async () => {
      try {
        await axios.get(HEALTH_URL, { timeout: 5000 })
        setStatus('ready')
      } catch {
        attempts++
        if (attempts >= 3) setStatus('slow') // show message after 3 fails
        if (attempts < maxAttempts) setTimeout(check, 3000)
        else setStatus('ready') // give up and show app anyway
      }
    }

    check()
  }, [])

  if (status === 'ready') return children

  return (
    <div style={{
      minHeight: '100vh',
      background: 'linear-gradient(135deg, #1a0533 0%, #0f0f1a 100%)',
      display: 'flex',
      flexDirection: 'column',
      alignItems: 'center',
      justifyContent: 'center',
      fontFamily: 'Inter, sans-serif',
      color: '#fff',
      gap: '24px',
      padding: '24px',
      textAlign: 'center'
    }}>
      {/* Spinner */}
      <div style={{
        width: '56px',
        height: '56px',
        border: '4px solid rgba(168,85,247,0.2)',
        borderTop: '4px solid #a855f7',
        borderRadius: '50%',
        animation: 'spin 1s linear infinite'
      }} />

      <style>{`@keyframes spin { to { transform: rotate(360deg); } }`}</style>

      <div>
        <h2 style={{ fontSize: '1.5rem', fontWeight: 600, marginBottom: '8px' }}>
          {status === 'slow' ? 'Waking up the server...' : 'Loading CertFlow AI...'}
        </h2>
        {status === 'slow' && (
          <p style={{ color: 'rgba(255,255,255,0.6)', fontSize: '0.95rem', maxWidth: '360px' }}>
            The server is starting up — this takes about 30–60 seconds on first load.
            Hang tight!
          </p>
        )}
      </div>
    </div>
  )
}
