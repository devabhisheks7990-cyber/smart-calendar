import React, { useState } from 'react'
import EventCard from './EventCard'
import EventActionMenu from './EventActionMenu'
import { ThumbsUp, ThumbsDown, Pencil, Copy, Check, Bot, User } from 'lucide-react'

export default function MessageBubble({ role, content, events, isDark = true, onEventAction, onEdit }) {
  const isUser = role === 'user'
  const [selectedEvent, setSelectedEvent] = useState(null)
  const [feedback, setFeedback] = useState(null)
  const [copied, setCopied] = useState(false)
  const [isEditing, setIsEditing] = useState(false)
  const [editText, setEditText] = useState(content)
  
  const hasEvents = events && events.length > 0
  const isEventList = hasEvents && content.toLowerCase().includes('event')
  
  const sortedEvents = hasEvents 
    ? [...events].sort((a, b) => new Date(a.start) - new Date(b.start))
    : []
  
  const handleCopy = async () => {
    await navigator.clipboard.writeText(content)
    setCopied(true)
    setTimeout(() => setCopied(false), 2000)
  }

  const handleEditSubmit = () => {
    if (editText.trim() && editText !== content) {
      onEdit?.(editText.trim())
    }
    setIsEditing(false)
  }
  
  const handleEventClick = (event) => {
    setSelectedEvent(event)
  }
  
  const handleAction = (action, value) => {
    if (onEventAction && selectedEvent) {
      onEventAction(selectedEvent, action, value)
    }
    setSelectedEvent(null)
  }
  
  return (
    <div className={`message-enter flex ${isUser ? 'justify-end' : 'justify-start'} group`}>
      <div className={`flex gap-3 max-w-[80%] ${isUser ? 'flex-row-reverse' : 'flex-row'}`}>
        {/* Avatar */}
        <div className={`flex-shrink-0 w-9 h-9 rounded-full flex items-center justify-center ${
          isUser 
            ? (isDark ? 'bg-blue-500' : 'bg-blue-600')
            : (isDark ? 'bg-neutral-700' : 'bg-neutral-200')
        }`}>
          {isUser ? (
            <User className="w-5 h-5 text-white" strokeWidth={2} />
          ) : (
            <Bot className={`w-5 h-5 ${isDark ? 'text-neutral-300' : 'text-neutral-600'}`} strokeWidth={2} />
          )}
        </div>
        
        {/* Content */}
        <div className={`space-y-2 ${isUser ? 'items-end' : 'items-start'}`}>
          {/* Message Bubble */}
          <div className={`relative inline-block px-4 py-3 rounded-2xl max-w-full ${
            isUser 
              ? (isDark ? 'bg-blue-500 text-white' : 'bg-blue-600 text-white')
              : (isDark ? 'bg-neutral-800 text-neutral-100' : 'bg-white text-neutral-900 border border-neutral-200')
          } ${isUser ? 'rounded-br-md' : 'rounded-bl-md'}`}>
            {isEditing ? (
              <div className="space-y-2 min-w-[200px]">
                <textarea
                  value={editText}
                  onChange={(e) => setEditText(e.target.value)}
                  className={`w-full bg-white/10 border border-white/20 rounded-lg px-3 py-2 text-sm resize-none focus:outline-none focus:border-white/40 text-white placeholder-white/50`}
                  rows={2}
                  autoFocus
                />
                <div className="flex gap-2">
                  <button
                    onClick={handleEditSubmit}
                    className="px-3 py-1 bg-white/20 hover:bg-white/30 rounded-md text-xs font-medium transition-colors"
                  >
                    Update
                  </button>
                  <button
                    onClick={() => {
                      setIsEditing(false)
                      setEditText(content)
                    }}
                    className="px-3 py-1 bg-white/10 hover:bg-white/20 rounded-md text-xs font-medium transition-colors"
                  >
                    Cancel
                  </button>
                </div>
              </div>
            ) : (
              <div className="text-[15px] leading-relaxed whitespace-pre-wrap">
                {content}
              </div>
            )}
          </div>
          
          {/* Events Grid */}
          {!isUser && hasEvents && (
            <div className="mt-4 space-y-3">
              {isEventList && (
                <p className={`text-sm font-medium ${isDark ? 'text-neutral-500' : 'text-neutral-400'}`}>
                  Your events
                </p>
              )}
              <div className="grid gap-2" style={{ gridTemplateColumns: 'repeat(auto-fill, minmax(260px, 1fr))' }}>
                {sortedEvents.map((event, idx) => (
                  <EventCard 
                    key={idx} 
                    event={event} 
                    isDark={isDark}
                    onClick={() => handleEventClick(event)}
                    isSelected={selectedEvent?.id === event.id}
                  />
                ))}
              </div>
            </div>
          )}
          
          {/* Action buttons for AI response */}
          {!isUser && (
            <div className="flex items-center gap-1 opacity-0 group-hover:opacity-100 transition-opacity duration-200">
              <button
                onClick={() => setFeedback(feedback === 'like' ? null : 'like')}
                className={`p-1.5 rounded-md transition-all duration-200 ${
                  feedback === 'like' 
                    ? 'bg-emerald-500/20 text-emerald-500' 
                    : isDark 
                      ? 'text-neutral-500 hover:text-neutral-300 hover:bg-neutral-800' 
                      : 'text-neutral-400 hover:text-neutral-600 hover:bg-neutral-100'
                }`}
              >
                <ThumbsUp className="w-3.5 h-3.5" />
              </button>
              <button
                onClick={() => setFeedback(feedback === 'dislike' ? null : 'dislike')}
                className={`p-1.5 rounded-md transition-all duration-200 ${
                  feedback === 'dislike' 
                    ? 'bg-rose-500/20 text-rose-500' 
                    : isDark 
                      ? 'text-neutral-500 hover:text-neutral-300 hover:bg-neutral-800' 
                      : 'text-neutral-400 hover:text-neutral-600 hover:bg-neutral-100'
                }`}
              >
                <ThumbsDown className="w-3.5 h-3.5" />
              </button>
            </div>
          )}
        </div>
        
        {/* Action buttons for user message */}
        {isUser && (
          <div className="flex flex-col gap-1 opacity-0 group-hover:opacity-100 transition-opacity duration-200">
            <button
              onClick={() => setIsEditing(!isEditing)}
              className={`p-1.5 rounded-md transition-all duration-200 ${
                isDark 
                  ? 'text-neutral-500 hover:text-blue-400 hover:bg-neutral-800' 
                  : 'text-neutral-400 hover:text-blue-600 hover:bg-neutral-100'
              }`}
            >
              <Pencil className="w-3.5 h-3.5" />
            </button>
            <button
              onClick={handleCopy}
              className={`p-1.5 rounded-md transition-all duration-200 ${
                copied 
                  ? 'bg-emerald-500/20 text-emerald-500' 
                  : isDark 
                    ? 'text-neutral-500 hover:text-blue-400 hover:bg-neutral-800' 
                    : 'text-neutral-400 hover:text-blue-600 hover:bg-neutral-100'
              }`}
            >
              {copied ? <Check className="w-3.5 h-3.5" /> : <Copy className="w-3.5 h-3.5" />}
            </button>
          </div>
        )}
      </div>
      
      {/* Action Menu Modal */}
      {selectedEvent && (
        <EventActionMenu
          event={selectedEvent}
          isDark={isDark}
          onClose={() => setSelectedEvent(null)}
          onAction={handleAction}
        />
      )}
    </div>
  )
}
