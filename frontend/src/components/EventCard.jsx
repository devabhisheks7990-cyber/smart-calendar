import React from 'react'
import dayjs from 'dayjs'
import utc from 'dayjs/plugin/utc'
import timezone from 'dayjs/plugin/timezone'
import { Calendar, Clock, Users, ExternalLink } from 'lucide-react'

dayjs.extend(utc)
dayjs.extend(timezone)

export default function EventCard({ event, onClick, isSelected, isDark = true }) {
  const start = dayjs.utc(event.start).tz(dayjs.tz.guess())
  const end = dayjs.utc(event.end).tz(dayjs.tz.guess())
  const hasEnd = end.isValid() && !end.isSame(start)
  
  const formatTime = (date) => {
    return date.format('MMM D · h:mm A')
  }
  
  const timeDisplay = hasEnd 
    ? `${formatTime(start)} – ${end.format('h:mm A z')}`
    : formatTime(start)
  
  const isMicrosoft = event.provider === 'microsoft'
  const calendarName = isMicrosoft ? 'Outlook' : 'Google'
  
  return (
    <div 
      onClick={onClick}
      className={`group relative p-4 rounded-xl cursor-pointer transition-all duration-300 card-hover ${
        isDark 
          ? 'bg-neutral-800/50 hover:bg-neutral-800 border border-neutral-700/50' 
          : 'bg-white/80 hover:bg-white border border-neutral-200/60 shadow-sm'
      } ${isSelected ? 'ring-2 ring-blue-500/50' : ''}`}
    >
      {/* Provider indicator line */}
      <div className={`absolute left-0 top-4 bottom-4 w-1 rounded-full ${
        isMicrosoft ? 'bg-violet-500' : 'bg-blue-500'
      }`} />
      
      <div className="flex items-start gap-3 pl-3">
        {/* Icon Container - Fixed visibility */}
        <div className={`p-2 rounded-lg flex-shrink-0 ${
          isMicrosoft 
            ? (isDark ? 'bg-violet-500/20' : 'bg-violet-100') 
            : (isDark ? 'bg-blue-500/20' : 'bg-blue-100')
        }`}>
          <Calendar className={`w-5 h-5 ${isMicrosoft ? 'text-violet-400' : 'text-blue-500'}`} strokeWidth={2} />
        </div>
        
        <div className="flex-1 min-w-0">
          <div className="flex items-center gap-2">
            <h4 className={`font-semibold text-sm truncate ${isDark ? 'text-neutral-100' : 'text-neutral-900'}`}>
              {event.title || 'Untitled'}
            </h4>
            {event.teamsLink && (
              <span className={`text-[10px] font-medium px-2 py-0.5 rounded-full ${
                isDark ? 'bg-violet-500/20 text-violet-300' : 'bg-violet-100 text-violet-700'
              }`}>
                Teams
              </span>
            )}
          </div>
          
          <div className={`flex items-center gap-1.5 mt-2 text-xs ${isDark ? 'text-neutral-400' : 'text-neutral-500'}`}>
            <Clock className="w-4 h-4 flex-shrink-0" strokeWidth={2} />
            <span className="font-medium">{timeDisplay}</span>
          </div>
          
          {event.attendees && event.attendees.length > 0 && (
            <div className={`flex items-center gap-1.5 mt-1.5 text-xs ${isDark ? 'text-neutral-500' : 'text-neutral-400'}`}>
              <Users className="w-4 h-4 flex-shrink-0" strokeWidth={2} />
              <span>{event.attendees.length} attendee{event.attendees.length > 1 ? 's' : ''}</span>
            </div>
          )}
          
          {event.link && (
            <a 
              href={event.link}
              target="_blank"
              rel="noopener noreferrer"
              onClick={(e) => e.stopPropagation()}
              className={`inline-flex items-center gap-1.5 mt-3 text-xs font-medium transition-colors ${
                isMicrosoft 
                  ? 'text-violet-400 hover:text-violet-300' 
                  : 'text-blue-500 hover:text-blue-400'
              }`}
            >
              <ExternalLink className="w-4 h-4 flex-shrink-0" strokeWidth={2} />
              Open in {calendarName}
            </a>
          )}
        </div>
      </div>
    </div>
  )
}
