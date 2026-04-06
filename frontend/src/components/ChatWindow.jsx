import React, { useState, useRef, useEffect } from 'react'
import MessageBubble from './MessageBubble'
import { Send, ArrowUp } from 'lucide-react'

const API_URL = 'http://localhost:8000'

export default function ChatWindow({ isDark = true }) {
  const [messages, setMessages] = useState([
    { 
      role: 'assistant', 
      content: 'Hi there! I\'m your calendar assistant. I can help you schedule meetings, check your availability, manage events, and more. What would you like to do?' 
    }
  ])
  const [input, setInput] = useState('')
  const [isLoading, setIsLoading] = useState(false)
  const messagesEndRef = useRef(null)

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth', block: 'end' })
  }

  useEffect(() => {
    scrollToBottom()
  }, [messages])

  const handleSubmit = async (e) => {
    e.preventDefault()
    if (!input.trim() || isLoading) return

    const userMessage = input.trim()
    setInput('')
    setMessages(prev => [...prev, { role: 'user', content: userMessage }])
    setIsLoading(true)

    const history = messages.map(m => ({ role: m.role, content: m.content }))

    try {
      const response = await fetch(`${API_URL}/chat`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ message: userMessage, history })
      })

      if (!response.ok) throw new Error('Failed to get response')

      const data = await response.json()
      
      setMessages(prev => [
        ...prev,
        { 
          role: 'assistant', 
          content: data.response,
          events: data.events
        }
      ])
    } catch (error) {
      setMessages(prev => [
        ...prev,
        { 
          role: 'assistant', 
          content: 'Sorry, I encountered an error. Please check that the backend server is running on port 8000.' 
        }
      ])
    } finally {
      setIsLoading(false)
    }
  }

  const handleKeyDown = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault()
      handleSubmit(e)
    }
  }

  const handleEventAction = (event, action, value) => {
    let message = ''
    
    switch (action) {
      case 'add_attendee':
        message = `Add ${value} to "${event.title}" event`
        break
      case 'change_time':
        if (typeof value === 'object' && value.start && value.end) {
          message = `Change "${event.title}" event time to ${value.start} to ${value.end}`
        } else {
          message = `Change "${event.title}" event time to ${value}`
        }
        break
      case 'cancel_event':
        message = `Cancel the "${event.title}" event`
        break
      default:
        return
    }
    
    setInput(message)
    setTimeout(() => {
      const fakeEvent = { preventDefault: () => {} }
      handleSubmit(fakeEvent)
    }, 100)
  }

  const handleEditMessage = (messageIndex, newContent) => {
    // Update the message at the specified index
    setMessages(prev => {
      const updated = [...prev]
      updated[messageIndex] = { ...updated[messageIndex], content: newContent }
      // Remove all messages after this one (the AI response and subsequent)
      return updated.slice(0, messageIndex + 1)
    })
    
    // Resubmit the edited message to get new AI response
    setTimeout(() => {
      const history = messages.slice(0, messageIndex).map(m => ({ role: m.role, content: m.content }))
      submitToAI(newContent, history)
    }, 100)
  }

  const submitToAI = async (message, history) => {
    setIsLoading(true)
    
    try {
      const response = await fetch(`${API_URL}/chat`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ message, history })
      })

      if (!response.ok) throw new Error('Failed to get response')

      const data = await response.json()
      
      setMessages(prev => [
        ...prev,
        { 
          role: 'assistant', 
          content: data.response,
          events: data.events
        }
      ])
    } catch (error) {
      setMessages(prev => [
        ...prev,
        { 
          role: 'assistant', 
          content: 'Sorry, I encountered an error. Please check that the backend server is running on port 8000.' 
        }
      ])
    } finally {
      setIsLoading(false)
    }
  }

  return (
    <div className={`flex flex-col h-full transition-colors duration-300 ${isDark ? 'bg-[#0a0a0a]' : 'bg-[#fafafa]'}`}>
      {/* Messages Area */}
      <div className={`flex-1 overflow-y-auto px-8 py-8 space-y-6 ${isDark ? 'bg-[#0a0a0a]' : 'bg-[#fafafa]'}`}>
        <div className="w-full mx-auto space-y-6">
          {messages.map((msg, idx) => (
            <MessageBubble 
              key={idx}
              role={msg.role} 
              content={msg.content}
              events={msg.events}
              isDark={isDark}
              onEventAction={handleEventAction}
              onEdit={msg.role === 'user' ? (newContent) => handleEditMessage(idx, newContent) : undefined}
            />
          ))}
          
          {isLoading && (
            <div className="flex justify-start">
              <div className={`flex items-center gap-3 px-4 py-3 rounded-2xl rounded-tl-md ${isDark ? 'bg-neutral-800/80' : 'bg-white/80 border border-neutral-200'} backdrop-blur-sm`}>
                <div className={`w-2 h-2 rounded-full typing-dot ${isDark ? 'bg-neutral-400' : 'bg-neutral-500'}`} />
                <div className={`w-2 h-2 rounded-full typing-dot ${isDark ? 'bg-neutral-400' : 'bg-neutral-500'}`} />
                <div className={`w-2 h-2 rounded-full typing-dot ${isDark ? 'bg-neutral-400' : 'bg-neutral-500'}`} />
              </div>
            </div>
          )}
          
          <div ref={messagesEndRef} />
        </div>
      </div>
      
      {/* Input Area */}
      <div className={`flex-none px-8 py-4 border-t ${isDark ? 'border-neutral-800/60 bg-[#0a0a0a]/90' : 'border-neutral-200/60 bg-white/90'} backdrop-blur-md`}>
        <div className="w-full mx-auto">
          <form onSubmit={handleSubmit} className="relative">
            <input
              type="text"
              value={input}
              onChange={(e) => setInput(e.target.value)}
              onKeyDown={(e) => e.key === 'Enter' && !e.shiftKey && handleSubmit(e)}
              placeholder="Ask me anything about your calendar..."
              disabled={isLoading}
              className={`w-full pr-12 pl-4 py-3.5 rounded-xl text-sm transition-all duration-200 focus:outline-none focus:ring-2 ${
                isDark 
                  ? 'bg-neutral-800/80 border border-neutral-700/50 text-neutral-100 placeholder-neutral-500 focus:border-blue-500/50 focus:ring-blue-500/20' 
                  : 'bg-neutral-100/80 border border-neutral-200/50 text-neutral-900 placeholder-neutral-400 focus:border-blue-500/50 focus:ring-blue-500/20'
              }`}
            />
            <button 
              type="submit" 
              disabled={isLoading || !input.trim()}
              className={`absolute right-2 top-1/2 -translate-y-1/2 p-2 rounded-lg transition-all duration-200 btn-press disabled:opacity-40 ${
                isDark 
                  ? 'bg-blue-500 hover:bg-blue-400 text-white disabled:bg-neutral-700' 
                  : 'bg-blue-600 hover:bg-blue-500 text-white disabled:bg-neutral-300'
              }`}
            >
              <ArrowUp className="w-4 h-4" />
            </button>
          </form>
          <p className={`text-center text-xs mt-2 ${isDark ? 'text-neutral-600' : 'text-neutral-400'}`}>
            Press Enter to send
          </p>
        </div>
      </div>
    </div>
  )
}
