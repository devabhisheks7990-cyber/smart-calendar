# Intelligent Calendar Assistant

An AI-powered calendar assistant that uses natural language to manage your Google Calendar and Microsoft Outlook/Teams schedules. Built with FastAPI, React, and Groq LLM.

## Overview

This project implements an **agentic calendar assistant** that reasons through scheduling requests and executes calendar operations via tool calling. It supports both Google Calendar and Microsoft Outlook/Teams.

### Demo Scenarios

1. **Schedule with availability check:**
   - *"Schedule a 1-hour product sync with Sarah next Tuesday afternoon, make sure I'm free"*
   - Agent checks availability → finds slot → creates event → confirms

2. **Add attendee to existing event:**
   - *"Add sarah@example.com to the Team Sync meeting"*
   - Agent finds event → updates with new attendee → confirms

3. **Create Teams meeting (bonus):**
   - *"Schedule a Teams call with the team for Monday at 2pm"*
   - Creates event with Microsoft Teams join link

## Tech Stack

| Component | Technology |
|-----------|-----------|
| Backend | Python + FastAPI |
| Frontend | React + Vite + TailwindCSS |
| AI Model | Groq API (llama-3.3-70b-versatile) |
| Calendar APIs | Google Calendar |
| Date Parsing | dateutil (natural language) |
| Auth | OAuth 2.0 (pre-authorized tokens) |

## Prerequisites

- Python 3.11+
- Node.js 18+
- Google Cloud Console account
- Groq API key
- (Optional) Microsoft Azure account for Teams integration

## Quick Start

### 1. Google Calendar Setup

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project → Enable **Google Calendar API**
3. Go to **Credentials** → **Create Credentials** → **OAuth client ID** → **Desktop app**
4. Download JSON and save as `backend/credentials.json`
5. Run auth script: `cd backend && python auth.py`
6. Complete OAuth flow to create `token.json`

### 2. Groq API Key

1. Visit [console.groq.com](https://console.groq.com)
2. Create API key → Add to `backend/.env`: `GROQ_API_KEY=your_key`

### 3. Backend Setup

```bash
cd backend

# Create and activate virtual environment (folder is named 'env')
python -m venv env
env\Scripts\activate.bat  # Windows
# source env/bin/activate  # macOS/Linux

# Install dependencies
pip install -r requirements.txt

# Create environment file
cp .env.example .env
# Edit .env with your GROQ_API_KEY

# Start server (use the startup script or manual)
start_server.bat  # Windows
# OR manually: uvicorn main:app --reload --port 8000
```

### 4. Frontend Setup

```bash
cd frontend
npm install
npm run dev
```

Open [http://localhost:5173](http://localhost:5173)

## Bonus Features Implemented

### 1. Update Event Functionality
- Add attendees to existing events
- Modify event time/title
- Agent automatically finds event ID before updating

### 2. Modern Chat UI Enhancements
- **Dark/Light mode toggle** - Theme switching with smooth transitions
- **Interactive message actions:**
  - 👍/👎 Like/Dislike on AI responses
  - ✏️ Edit user messages (with AI re-response)
  - 📋 Copy message content
- **Auto-fit event cards grid** - Adapts to screen width
- **Compact message bubbles** - Width adapts to text length
- **Bot/User icons** instead of text labels

### 3. Microsoft Teams Integration
- Create Teams meetings with automatic join links
- Unified interface for both Google and Microsoft calendars

Try these natural language commands:

1. **"What's on my calendar this week?"**
   - Lists all your events for the next 7 days

2. **"Am I free tomorrow at 3pm?"**
   - Checks availability for a specific time slot

3. **"Schedule a 1-hour product sync with sarah@example.com next Tuesday afternoon"**
   - Finds a free slot Tuesday afternoon, creates the event, sends invite to Sarah

4. **"Find me a free hour on Friday for a team standup"**
   - Searches 9am-6pm Friday for available 60-minute blocks

5. **"Book a meeting called 'Design Review' with john@example.com and kate@example.com on Thursday at 2pm"**
   - Creates the event at exactly 2pm with both attendees

## Assumptions Made

1. **Single user system**: Pre-authorized with one Google account via token.json
2. **Working hours**: 9 AM to 6 PM for free slot searches
3. **Timezone handling**: System local timezone is used, converted to UTC for API calls
4. **Meeting duration**: Default 60 minutes unless specified otherwise
5. **Authentication**: OAuth flow is run once manually before starting the server

## What I Would Improve With More Time

1. **Multi-user support**: Add proper user management with database-backed tokens
2. **Better date parsing**: Integrate a dedicated NLP date parser for more natural expressions
3. **Recurring events**: Support for creating and managing recurring meetings
4. **Email notifications**: Custom email templates for meeting invites
5. **Calendar syncing**: Real-time webhook updates when events change
6. **Conflict resolution**: Smarter suggestions when requested times are busy
7. **Meeting rooms**: Integration with room/resource booking systems
8. **Voice input**: Speech-to-text for hands-free scheduling
9. **Mobile app**: React Native version for on-the-go scheduling
10. **Analytics dashboard**: Insights into meeting patterns and time usage

## Project Structure

```
smart-calendar/
├── backend/
│   ├── main.py                 # FastAPI endpoints
│   ├── agent.py                # CalendarAgent with Groq integration
│   ├── tools.py                # Tool definitions and executor
│   ├── unified_calendar.py     # Unified Google + Microsoft service
│   ├── google_calendar.py      # Google Calendar API wrapper
│   ├── microsoft_calendar.py   # Microsoft Graph API wrapper (bonus)
│   ├── auth.py                 # Google OAuth helper
│   ├── auth_microsoft.py       # Microsoft OAuth helper (bonus)
│   ├── requirements.txt        # Python dependencies
│   ├── .env.example            # Environment template
│   └── start_server.bat        # Windows startup script
├── frontend/
│   ├── src/
│   │   ├── App.jsx             # Main layout component
│   │   ├── main.jsx            # React entry point
│   │   ├── index.css           # Tailwind + custom styles
│   │   └── components/
│   │       ├── ChatWindow.jsx      # Main chat interface
│   │       ├── MessageBubble.jsx   # Message rendering + actions
│   │       ├── EventCard.jsx       # Event display component
│   │       └── EventActionMenu.jsx # Event modification UI
│   ├── index.html
│   ├── package.json
│   └── vite.config.js
├── .env.example
├── .gitignore
└── README.md
```

## Architecture Decisions

### Manual Tool Calling
Used manual tool calling (prompt-based) instead of Groq's native tool calling:
- More reliable with Llama models
- Better control over execution flow
- Easier to debug and iterate

### Unified Calendar Service
Created a unified service layer abstracting Google and Microsoft APIs:
- Single interface for both providers
- Auto-detection based on email domain
- Provider-agnostic tool definitions

### Date Parsing Strategy
Used `dateutil.parser` with fuzzy matching:
- Handles natural language: "9th april 2026 at 2pm"
- Timezone conversion at agent level
- Fallback to standard formats

## Troubleshooting

**"Space not allowed in string format specifier" error:**
- Virtual environment not activated or dependencies missing
- Run: `env\Scripts\activate.bat` then `pip install -r requirements.txt`

**"No module named 'google'":**
- Virtual environment not activated
- Run: `env\Scripts\activate.bat` (Windows) or `source env/bin/activate` (macOS/Linux)

**"Google Calendar not authenticated":**
- Run `python auth.py` in backend directory
- Ensure `credentials.json` and `token.json` exist

**"Failed to get response" from frontend:**
- Backend must be running on port 8000
- Check CORS settings in `main.py`

**Date parsing not working:**
- Ensure `python-dateutil` is installed: `pip install python-dateutil`
- Check backend logs for parsing errors

**Update event not working:**
- Agent needs to call `list_events` first to get event_id
- Ensure event name matches exactly in natural language

## License

MIT License - feel free to use and modify as needed.
