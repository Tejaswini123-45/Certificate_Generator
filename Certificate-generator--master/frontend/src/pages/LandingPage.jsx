import { Link } from 'react-router-dom'
import { Award, Shield, Zap, ArrowRight } from 'lucide-react'

export default function LandingPage() {
  return (
    <div className="min-h-screen">
      {/* Hero Section */}
      <div className="container mx-auto px-4 py-20">
        <div className="text-center max-w-4xl mx-auto">
          <h1 className="text-6xl font-bold mb-6 bg-gradient-to-r from-purple-200 via-accent to-purple-200 bg-clip-text text-transparent">
            CertFlow AI
          </h1>
          <p className="text-3xl font-light mb-4 text-purple-100">
            Generate. Verify. Deliver.
          </p>
          <p className="text-xl text-purple-200 mb-12">
            The modern way to create and distribute certificates for your events
          </p>
          
          <div className="flex gap-6 justify-center">
            <Link to="/claim" className="btn-primary text-lg px-8 py-4">
              Claim Certificate <ArrowRight className="inline ml-2" size={20} />
            </Link>
            <Link to="/admin/login" className="btn-secondary text-lg px-8 py-4">
              Admin Portal
            </Link>
          </div>
        </div>

        {/* Features */}
        <div className="grid md:grid-cols-3 gap-8 mt-24">
          <div className="card text-center">
            <div className="bg-accent/20 w-16 h-16 rounded-full flex items-center justify-center mx-auto mb-4">
              <Zap className="text-accent" size={32} />
            </div>
            <h3 className="text-2xl font-semibold mb-3">Lightning Fast</h3>
            <p className="text-purple-200">
              Generate thousands of certificates in seconds with our automated workflow
            </p>
          </div>

          <div className="card text-center">
            <div className="bg-accent/20 w-16 h-16 rounded-full flex items-center justify-center mx-auto mb-4">
              <Shield className="text-accent" size={32} />
            </div>
            <h3 className="text-2xl font-semibold mb-3">Secure Verification</h3>
            <p className="text-purple-200">
              One-time tokens and email verification ensure only valid participants claim certificates
            </p>
          </div>

          <div className="card text-center">
            <div className="bg-accent/20 w-16 h-16 rounded-full flex items-center justify-center mx-auto mb-4">
              <Award className="text-accent" size={32} />
            </div>
            <h3 className="text-2xl font-semibold mb-3">Professional Quality</h3>
            <p className="text-purple-200">
              Customize fonts, colors, and positioning for pixel-perfect certificates
            </p>
          </div>
        </div>

        {/* How It Works */}
        <div className="mt-24 max-w-3xl mx-auto">
          <h2 className="text-4xl font-bold text-center mb-12">How It Works</h2>
          
          <div className="space-y-8">
            <div className="flex gap-6 items-start">
              <div className="bg-accent text-white w-10 h-10 rounded-full flex items-center justify-center font-bold flex-shrink-0">
                1
              </div>
              <div>
                <h3 className="text-xl font-semibold mb-2">Admin Creates Event</h3>
                <p className="text-purple-200">Upload template, customize design, add participants</p>
              </div>
            </div>

            <div className="flex gap-6 items-start">
              <div className="bg-accent text-white w-10 h-10 rounded-full flex items-center justify-center font-bold flex-shrink-0">
                2
              </div>
              <div>
                <h3 className="text-xl font-semibold mb-2">Participants Receive Email</h3>
                <p className="text-purple-200">Secure verification link sent automatically</p>
              </div>
            </div>

            <div className="flex gap-6 items-start">
              <div className="bg-accent text-white w-10 h-10 rounded-full flex items-center justify-center font-bold flex-shrink-0">
                3
              </div>
              <div>
                <h3 className="text-xl font-semibold mb-2">Claim & Download</h3>
                <p className="text-purple-200">One-click verification and instant certificate download</p>
              </div>
            </div>
          </div>
        </div>
      </div>

      {/* Footer */}
      <footer className="border-t border-purple-500/20 mt-24 py-8">
        <div className="container mx-auto px-4 text-center text-purple-300">
          <p>© 2024 CertFlow AI. Built for modern event organizers.</p>
        </div>
      </footer>
    </div>
  )
}
