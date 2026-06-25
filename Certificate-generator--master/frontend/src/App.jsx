import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom'
import { Toaster } from 'react-hot-toast'
import { useAuthStore } from './store/authStore'
import WakeUpScreen from './components/WakeUpScreen'

// Pages
import AdminLogin from './pages/AdminLogin'
import AdminDashboard from './pages/AdminDashboard'
import ParticipantClaim from './pages/ParticipantClaim'
import VerifyEmail from './pages/VerifyEmail'
import LandingPage from './pages/LandingPage'

function ProtectedRoute({ children }) {
  const { isAuthenticated } = useAuthStore()
  return isAuthenticated ? children : <Navigate to="/admin/login" />
}

function App() {
  return (
    <WakeUpScreen>
    <BrowserRouter>
      <Toaster 
        position="top-right"
        toastOptions={{
          style: {
            background: '#2D1B4E',
            color: '#fff',
            border: '1px solid rgba(168, 85, 247, 0.3)'
          }
        }}
      />
      <Routes>
        <Route path="/" element={<LandingPage />} />
        <Route path="/claim" element={<ParticipantClaim />} />
        <Route path="/verify" element={<VerifyEmail />} />
        <Route path="/admin/login" element={<AdminLogin />} />
        <Route 
          path="/admin/dashboard" 
          element={
            <ProtectedRoute>
              <AdminDashboard />
            </ProtectedRoute>
          } 
        />
      </Routes>
    </BrowserRouter>
    </WakeUpScreen>
  )
}

export default App
