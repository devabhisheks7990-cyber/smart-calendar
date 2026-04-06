import React, { useState, useEffect } from 'react'
import ChatWindow from './components/ChatWindow'
import { Calendar, Sparkles, Sun, Moon, Zap } from 'lucide-react'

function App() {
  const [isDark, setIsDark] = useState(true)

  useEffect(() => {
    if (isDark) {
      document.documentElement.classList.add('dark')
      document.body.style.backgroundColor = '#0a0a0a'
    } else {
      document.documentElement.classList.remove('dark')
      document.body.style.backgroundColor = '#fafafa'
    }
  }, [isDark])

  return (
    <div className={`h-screen flex flex-col overflow-hidden transition-colors duration-500 ${isDark ? 'bg-[#0a0a0a]' : 'bg-[#fafafa]'}`}>
      {/* Minimal Header */}
      <header className={`flex-none px-8 py-4 border-b ${isDark ? 'border-neutral-800/60 bg-[#0a0a0a]/80' : 'border-neutral-200/60 bg-white/80'} backdrop-blur-md`}>
        <div className="w-full flex items-center justify-between px-4">
          <div className="flex items-center gap-3">
            {/* Logo */}
            <div className={`relative w-10 h-10 rounded-xl flex items-center justify-center ${isDark ? 'bg-blue-500' : 'bg-blue-600'}`}>
              <Calendar className="w-5 h-5 text-white" strokeWidth={2} />
              <div className="absolute -top-0.5 -right-0.5 w-3 h-3 bg-amber-400 rounded-full flex items-center justify-center">
                <Sparkles className="w-1.5 h-1.5 text-amber-900" />
              </div>
            </div>
            
            {/* Title */}
            <div className="flex flex-col">
              <h1 className={`text-lg font-semibold tracking-tight ${isDark ? 'text-neutral-100' : 'text-neutral-900'}`}>
                Calendar Assistant
              </h1>
              <div className="flex items-center gap-1.5">
                <div className={`w-1.5 h-1.5 rounded-full bg-emerald-500 animate-pulse`} />
                <span className={`text-xs font-medium ${isDark ? 'text-neutral-500' : 'text-neutral-400'}`}>
                  AI Ready
                </span>
              </div>
            </div>
          </div>
          
          {/* Theme Toggle */}
          <button
            onClick={() => setIsDark(!isDark)}
            className={`p-2.5 rounded-lg transition-all duration-200 btn-press ${
              isDark 
                ? 'text-neutral-400 hover:text-amber-400 hover:bg-neutral-800' 
                : 'text-neutral-500 hover:text-amber-500 hover:bg-neutral-100'
            }`}
            aria-label="Toggle theme"
          >
            {isDark ? <Sun className="w-5 h-5" /> : <Moon className="w-5 h-5" />}
          </button>
        </div>
      </header>
      
      {/* Main Chat Area */}
      <main className="flex-1 overflow-hidden">
        <ChatWindow isDark={isDark} />
      </main>
    </div>
  )
}

export default App
