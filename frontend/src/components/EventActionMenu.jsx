import React, { useState } from 'react'
import { Users, Clock, X, Calendar, Trash2 } from 'lucide-react'
import dayjs from 'dayjs'

export default function EventActionMenu({ event, onClose, onAction, isDark = true }) {
  const [action, setAction] = useState(null)
  const [email, setEmail] = useState('')
  const [dateValue, setDateValue] = useState(dayjs(event.start).format('YYYY-MM-DD'))
  const [startTime, setStartTime] = useState(dayjs(event.start).format('HH:mm'))
  const [endTime, setEndTime] = useState(dayjs(event.end).format('HH:mm'))

  const handleAddAttendee = (e) => {
    e.preventDefault()
    if (email.trim()) {
      onAction('add_attendee', email.trim())
      onClose()
    }
  }

  const handleChangeTime = (e) => {
    e.preventDefault()
    if (dateValue && startTime && endTime) {
      const start = `${dateValue}T${startTime}`
      const end = `${dateValue}T${endTime}`
      onAction('change_time', { start, end })
      onClose()
    }
  }

  const handleCancel = () => {
    onAction('cancel_event', null)
    onClose()
  }

  if (action === 'add_attendee') {
    return (
      <div className={`fixed inset-0 ${isDark ? 'bg-black/60' : 'bg-gray-900/40'} backdrop-blur-sm flex items-center justify-center z-50 animate-in fade-in duration-200`}>
        <div className={`${isDark ? 'bg-dark-800/95 border-dark-600' : 'bg-white/95 border-gray-200'} border rounded-2xl p-6 w-96 max-w-[90vw] shadow-2xl animate-in zoom-in-95 duration-200`}>
          <div className="flex items-center gap-3 mb-5">
            <div className={`w-10 h-10 ${isDark ? 'bg-blue-500/20' : 'bg-blue-100'} rounded-xl flex items-center justify-center`}>
              <Users className={`w-5 h-5 ${isDark ? 'text-blue-400' : 'text-blue-600'}`} />
            </div>
            <div>
              <h3 className={`font-semibold ${isDark ? 'text-white' : 'text-gray-900'}`}>Add Attendee</h3>
              <p className={`text-xs truncate max-w-[200px] ${isDark ? 'text-gray-400' : 'text-gray-500'}`}>{event.title}</p>
            </div>
          </div>
          
          <form onSubmit={handleAddAttendee}>
            <label className={`text-xs mb-2 block ${isDark ? 'text-gray-400' : 'text-gray-500'}`}>Email Address</label>
            <input
              type="email"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              placeholder="name@example.com"
              className={`w-full border rounded-xl px-4 py-3 text-sm focus:outline-none focus:border-blue-500 focus:ring-1 focus:ring-blue-500 transition-all ${
                isDark 
                  ? 'bg-dark-700 border-dark-600 text-white placeholder-gray-500' 
                  : 'bg-gray-50 border-gray-300 text-gray-900 placeholder-gray-400'
              }`}
              autoFocus
            />
            <div className="flex gap-3 mt-5">
              <button
                type="button"
                onClick={() => setAction(null)}
                className={`flex-1 py-3 rounded-xl text-sm font-medium transition-all hover:scale-[1.02] active:scale-[0.98] ${
                  isDark 
                    ? 'bg-dark-700 hover:bg-dark-600 text-gray-300' 
                    : 'bg-gray-100 hover:bg-gray-200 text-gray-700'
                }`}
              >
                Back
              </button>
              <button
                type="submit"
                disabled={!email.trim()}
                className="flex-1 bg-blue-600 hover:bg-blue-700 disabled:bg-dark-600 disabled:text-gray-500 text-white py-3 rounded-xl text-sm font-medium transition-all hover:scale-[1.02] active:scale-[0.98] shadow-lg shadow-blue-600/25"
              >
                Add
              </button>
            </div>
          </form>
        </div>
      </div>
    )
  }

  if (action === 'change_time') {
    return (
      <div className={`fixed inset-0 ${isDark ? 'bg-black/60' : 'bg-gray-900/40'} backdrop-blur-sm flex items-center justify-center z-50 animate-in fade-in duration-200`}>
        <div className={`${isDark ? 'bg-dark-800/95 border-dark-600' : 'bg-white/95 border-gray-200'} border rounded-2xl p-6 w-[420px] max-w-[90vw] shadow-2xl animate-in zoom-in-95 duration-200`}>
          <div className="flex items-center gap-3 mb-5">
            <div className={`w-10 h-10 ${isDark ? 'bg-green-500/20' : 'bg-green-100'} rounded-xl flex items-center justify-center`}>
              <Clock className={`w-5 h-5 ${isDark ? 'text-green-400' : 'text-green-600'}`} />
            </div>
            <div>
              <h3 className={`font-semibold ${isDark ? 'text-white' : 'text-gray-900'}`}>Change Time</h3>
              <p className={`text-xs truncate max-w-[200px] ${isDark ? 'text-gray-400' : 'text-gray-500'}`}>{event.title}</p>
            </div>
          </div>
          
          <form onSubmit={handleChangeTime}>
            <div className="space-y-4">
              <div>
                <label className={`text-xs mb-2 flex items-center gap-1.5 ${isDark ? 'text-gray-400' : 'text-gray-500'}`}>
                  <Calendar className="w-3 h-3" />
                  Date
                </label>
                <input
                  type="date"
                  value={dateValue}
                  onChange={(e) => setDateValue(e.target.value)}
                  className={`w-full border rounded-xl px-4 py-3 text-sm focus:outline-none focus:border-green-500 focus:ring-1 focus:ring-green-500 transition-all [color-scheme:dark] ${
                    isDark 
                      ? 'bg-dark-700 border-dark-600 text-white' 
                      : 'bg-gray-50 border-gray-300 text-gray-900'
                  }`}
                />
              </div>
              
              <div className="grid grid-cols-2 gap-3">
                <div>
                  <label className={`text-xs mb-2 flex items-center gap-1.5 ${isDark ? 'text-gray-400' : 'text-gray-500'}`}>
                    <Clock className="w-3 h-3" />
                    Start Time
                  </label>
                  <input
                    type="time"
                    value={startTime}
                    onChange={(e) => setStartTime(e.target.value)}
                    className={`w-full border rounded-xl px-4 py-3 text-sm focus:outline-none focus:border-green-500 focus:ring-1 focus:ring-green-500 transition-all [color-scheme:dark] ${
                      isDark 
                        ? 'bg-dark-700 border-dark-600 text-white' 
                        : 'bg-gray-50 border-gray-300 text-gray-900'
                    }`}
                  />
                </div>
                <div>
                  <label className={`text-xs mb-2 flex items-center gap-1.5 ${isDark ? 'text-gray-400' : 'text-gray-500'}`}>
                    <Clock className="w-3 h-3" />
                    End Time
                  </label>
                  <input
                    type="time"
                    value={endTime}
                    onChange={(e) => setEndTime(e.target.value)}
                    className={`w-full border rounded-xl px-4 py-3 text-sm focus:outline-none focus:border-green-500 focus:ring-1 focus:ring-green-500 transition-all [color-scheme:dark] ${
                      isDark 
                        ? 'bg-dark-700 border-dark-600 text-white' 
                        : 'bg-gray-50 border-gray-300 text-gray-900'
                    }`}
                  />
                </div>
              </div>
            </div>
            
            <div className="flex gap-3 mt-6">
              <button
                type="button"
                onClick={() => setAction(null)}
                className={`flex-1 py-3 rounded-xl text-sm font-medium transition-all hover:scale-[1.02] active:scale-[0.98] ${
                  isDark 
                    ? 'bg-dark-700 hover:bg-dark-600 text-gray-300' 
                    : 'bg-gray-100 hover:bg-gray-200 text-gray-700'
                }`}
              >
                Back
              </button>
              <button
                type="submit"
                className="flex-1 bg-green-600 hover:bg-green-700 text-white py-3 rounded-xl text-sm font-medium transition-all hover:scale-[1.02] active:scale-[0.98] shadow-lg shadow-green-600/25"
              >
                Update
              </button>
            </div>
          </form>
        </div>
      </div>
    )
  }

  return (
    <div className={`fixed inset-0 ${isDark ? 'bg-black/40' : 'bg-black/20'} backdrop-blur-sm flex items-center justify-center z-50 animate-in fade-in duration-200`}>
      <div className={`${isDark ? 'bg-neutral-900 border-neutral-800' : 'bg-white border-neutral-200'} border rounded-2xl p-5 w-80 max-w-[90vw] shadow-2xl animate-in zoom-in-95 duration-200`}>
        <div className="flex items-center justify-between mb-4">
          <h3 className={`font-semibold text-base truncate pr-2 max-w-[220px] ${isDark ? 'text-neutral-100' : 'text-neutral-900'}`}>{event.title}</h3>
          <button 
            onClick={onClose} 
            className={`p-1.5 rounded-lg transition-all duration-200 ${isDark ? 'text-neutral-500 hover:text-neutral-300 hover:bg-neutral-800' : 'text-neutral-400 hover:text-neutral-600 hover:bg-neutral-100'}`}
          >
            <X className="w-4 h-4" />
          </button>
        </div>
        
        <p className={`text-xs font-medium mb-3 ${isDark ? 'text-neutral-500' : 'text-neutral-400'}`}>Actions</p>
        
        <div className="space-y-1.5">
          <button
            onClick={() => setAction('add_attendee')}
            className={`w-full flex items-center gap-3 px-3 py-2.5 rounded-xl text-left transition-all duration-200 group ${
              isDark 
                ? 'hover:bg-blue-500/10' 
                : 'hover:bg-blue-50'
            }`}
          >
            <div className={`w-8 h-8 rounded-lg flex items-center justify-center ${isDark ? 'bg-blue-500/10' : 'bg-blue-100'}`}>
              <Users className={`w-4 h-4 ${isDark ? 'text-blue-400' : 'text-blue-600'}`} />
            </div>
            <span className={`text-sm font-medium ${isDark ? 'text-neutral-200' : 'text-neutral-700'}`}>Add Attendee</span>
          </button>
          
          <button
            onClick={() => setAction('change_time')}
            className={`w-full flex items-center gap-3 px-3 py-2.5 rounded-xl text-left transition-all duration-200 group ${
              isDark 
                ? 'hover:bg-emerald-500/10' 
                : 'hover:bg-emerald-50'
            }`}
          >
            <div className={`w-8 h-8 rounded-lg flex items-center justify-center ${isDark ? 'bg-emerald-500/10' : 'bg-emerald-100'}`}>
              <Clock className={`w-4 h-4 ${isDark ? 'text-emerald-400' : 'text-emerald-600'}`} />
            </div>
            <span className={`text-sm font-medium ${isDark ? 'text-neutral-200' : 'text-neutral-700'}`}>Change Time</span>
          </button>
          
          <button
            onClick={handleCancel}
            className={`w-full flex items-center gap-3 px-3 py-2.5 rounded-xl text-left transition-all duration-200 group ${
              isDark 
                ? 'hover:bg-rose-500/10' 
                : 'hover:bg-rose-50'
            }`}
          >
            <div className={`w-8 h-8 rounded-lg flex items-center justify-center ${isDark ? 'bg-rose-500/10' : 'bg-rose-100'}`}>
              <Trash2 className={`w-4 h-4 ${isDark ? 'text-rose-400' : 'text-rose-600'}`} />
            </div>
            <span className={`text-sm font-medium ${isDark ? 'text-neutral-200' : 'text-neutral-700'}`}>Cancel Event</span>
          </button>
        </div>
      </div>
    </div>
  )
}
