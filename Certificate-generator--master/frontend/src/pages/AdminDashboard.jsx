import { useState, useEffect } from 'react'
import { useAuthStore } from '../store/authStore'
import { eventAPI, participantAPI } from '../services/api'
import toast from 'react-hot-toast'
import { 
  Plus, Upload, Users, Award, Settings, 
  LogOut, FileText, Mail, Trash2 
} from 'lucide-react'

export default function AdminDashboard() {
  const { user, logout } = useAuthStore()
  const [events, setEvents] = useState([])
  const [selectedEvent, setSelectedEvent] = useState(null)
  const [participants, setParticipants] = useState([])
  const [loading, setLoading] = useState(true)
  const [showCreateEvent, setShowCreateEvent] = useState(false)

  useEffect(() => {
    loadEvents()
  }, [])

  const loadEvents = async () => {
    try {
      const response = await eventAPI.list()
      setEvents(response.data)
    } catch (error) {
      toast.error('Failed to load events')
    } finally {
      setLoading(false)
    }
  }

  const loadParticipants = async (eventId) => {
    try {
      const response = await participantAPI.list(eventId)
      setParticipants(response.data)
    } catch (error) {
      toast.error('Failed to load participants')
    }
  }

  const handleEventSelect = (event) => {
    setSelectedEvent(event)
    loadParticipants(event.id)
  }

  const handleFileUpload = async (e, type) => {
    const file = e.target.files[0]
    if (!file || !selectedEvent) return

    try {
      if (type === 'template') {
        await eventAPI.uploadTemplate(selectedEvent.id, file)
        toast.success('Template uploaded!')
      } else if (type === 'excel') {
        const response = await participantAPI.uploadExcel(selectedEvent.id, file)
        toast.success(`Added ${response.data.total} participants`)
        loadParticipants(selectedEvent.id)
      }
    } catch (error) {
      toast.error(error.response?.data?.detail || 'Upload failed')
    }
  }

  const handleResendEmail = async (participantId) => {
    try {
      await participantAPI.resendEmail(participantId)
      toast.success('Email sent!')
    } catch (error) {
      toast.error('Failed to send email')
    }
  }

  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-accent mx-auto mb-4"></div>
          <p className="text-purple-200">Loading...</p>
        </div>
      </div>
    )
  }

  return (
    <div className="min-h-screen">
      {/* Header */}
      <header className="bg-purple-900/50 backdrop-blur-md border-b border-purple-500/20">
        <div className="container mx-auto px-4 py-4 flex justify-between items-center">
          <div>
            <h1 className="text-2xl font-bold">CertFlow AI</h1>
            <p className="text-sm text-purple-300">Admin Dashboard</p>
          </div>
          <div className="flex items-center gap-4">
            <span className="text-sm text-purple-200">{user?.email}</span>
            <button
              onClick={logout}
              className="btn-secondary flex items-center gap-2"
            >
              <LogOut size={16} />
              Logout
            </button>
          </div>
        </div>
      </header>

      <div className="container mx-auto px-4 py-8">
        <div className="grid lg:grid-cols-3 gap-6">
          {/* Events Sidebar */}
          <div className="lg:col-span-1">
            <div className="card">
              <div className="flex justify-between items-center mb-4">
                <h2 className="text-xl font-semibold">Events</h2>
                <button
                  onClick={() => setShowCreateEvent(true)}
                  className="btn-secondary flex items-center gap-2"
                >
                  <Plus size={16} />
                  New
                </button>
              </div>

              <div className="space-y-2">
                {events.length === 0 ? (
                  <p className="text-purple-300 text-sm text-center py-8">
                    No events yet. Create one to get started!
                  </p>
                ) : (
                  events.map((event) => (
                    <button
                      key={event.id}
                      onClick={() => handleEventSelect(event)}
                      className={`w-full text-left p-4 rounded-lg border transition-all ${
                        selectedEvent?.id === event.id
                          ? 'bg-accent/20 border-accent'
                          : 'bg-purple-800/30 border-purple-500/20 hover:bg-purple-700/30'
                      }`}
                    >
                      <h3 className="font-semibold mb-1">{event.name}</h3>
                      <div className="flex gap-4 text-xs text-purple-300">
                        <span className="flex items-center gap-1">
                          <Users size={12} />
                          {event.total_participants}
                        </span>
                        <span className="flex items-center gap-1">
                          <Award size={12} />
                          {event.claimed_count}
                        </span>
                      </div>
                    </button>
                  ))
                )}
              </div>
            </div>
          </div>

          {/* Main Content */}
          <div className="lg:col-span-2">
            {selectedEvent ? (
              <div className="space-y-6">
                {/* Event Header */}
                <div className="card">
                  <h2 className="text-2xl font-bold mb-2">{selectedEvent.name}</h2>
                  <p className="text-purple-300 mb-4">{selectedEvent.description}</p>
                  
                  <div className="grid grid-cols-3 gap-4">
                    <div className="bg-purple-800/30 rounded-lg p-4">
                      <p className="text-sm text-purple-300">Total Participants</p>
                      <p className="text-3xl font-bold">{selectedEvent.total_participants}</p>
                    </div>
                    <div className="bg-purple-800/30 rounded-lg p-4">
                      <p className="text-sm text-purple-300">Claimed</p>
                      <p className="text-3xl font-bold">{selectedEvent.claimed_count}</p>
                    </div>
                    <div className="bg-purple-800/30 rounded-lg p-4">
                      <p className="text-sm text-purple-300">Pending</p>
                      <p className="text-3xl font-bold">
                        {selectedEvent.total_participants - selectedEvent.claimed_count}
                      </p>
                    </div>
                  </div>
                </div>

                {/* Actions */}
                <div className="card">
                  <h3 className="text-lg font-semibold mb-4">Quick Actions</h3>
                  <div className="grid grid-cols-2 gap-4">
                    <label className="btn-secondary cursor-pointer flex items-center justify-center gap-2">
                      <Upload size={16} />
                      Upload Template
                      <input
                        type="file"
                        accept="image/png,image/jpeg"
                        onChange={(e) => handleFileUpload(e, 'template')}
                        className="hidden"
                      />
                    </label>
                    
                    <label className="btn-secondary cursor-pointer flex items-center justify-center gap-2">
                      <FileText size={16} />
                      Upload Excel
                      <input
                        type="file"
                        accept=".xlsx,.xls,.csv"
                        onChange={(e) => handleFileUpload(e, 'excel')}
                        className="hidden"
                      />
                    </label>
                  </div>
                </div>

                {/* Participants List */}
                <div className="card">
                  <h3 className="text-lg font-semibold mb-4">Participants</h3>
                  
                  {participants.length === 0 ? (
                    <p className="text-purple-300 text-center py-8">
                      No participants yet. Upload an Excel file to add them.
                    </p>
                  ) : (
                    <div className="space-y-2 max-h-96 overflow-y-auto">
                      {participants.map((p) => (
                        <div
                          key={p.id}
                          className="flex justify-between items-center p-3 bg-purple-800/30 rounded-lg"
                        >
                          <div>
                            <p className="font-medium">{p.registered_name}</p>
                            <p className="text-sm text-purple-300">{p.email}</p>
                          </div>
                          <div className="flex items-center gap-2">
                            <span
                              className={`text-xs px-2 py-1 rounded ${
                                p.status === 'claimed'
                                  ? 'bg-green-500/20 text-green-300'
                                  : 'bg-yellow-500/20 text-yellow-300'
                              }`}
                            >
                              {p.status}
                            </span>
                            {p.status === 'pending' && (
                              <button
                                onClick={() => handleResendEmail(p.id)}
                                className="text-accent hover:text-accent/80"
                                title="Resend email"
                              >
                                <Mail size={16} />
                              </button>
                            )}
                          </div>
                        </div>
                      ))}
                    </div>
                  )}
                </div>
              </div>
            ) : (
              <div className="card text-center py-12">
                <Award className="text-purple-400 mx-auto mb-4" size={48} />
                <h3 className="text-xl font-semibold mb-2">Select an Event</h3>
                <p className="text-purple-300">
                  Choose an event from the sidebar to manage participants and certificates
                </p>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  )
}
