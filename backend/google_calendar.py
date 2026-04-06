"""
Google Calendar API service wrapper with automatic token refresh.
"""

from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
from datetime import datetime, timedelta
from dateutil import parser as date_parser
from dateutil import tz
from dotenv import load_dotenv
import os

load_dotenv()


class GoogleCalendarService:
    SCOPES = ['https://www.googleapis.com/auth/calendar']
    
    def __init__(self):
        self.credentials_path = os.getenv('GOOGLE_CREDENTIALS_PATH', './credentials.json')
        self.token_path = os.getenv('GOOGLE_TOKEN_PATH', './token.json')
        self.service = self._build_service()
    
    def _build_service(self):
        if not os.path.exists(self.token_path):
            return None
        
        creds = Credentials.from_authorized_user_file(self.token_path, self.SCOPES)
        
        if creds.expired and creds.refresh_token:
            creds.refresh(Request())
            with open(self.token_path, 'w') as f:
                f.write(creds.to_json())
        
        return build('calendar', 'v3', credentials=creds)
    
    def check_availability(self, start_time: str, end_time: str) -> dict:
        try:
            if not self.service:
                return {
                    "success": False,
                    "error": "Google Calendar not authenticated. Run auth.py first."
                }
            
            body = {
                "timeMin": start_time,
                "timeMax": end_time,
                "items": [{"id": "primary"}]
            }
            
            result = self.service.freebusy().query(body=body).execute()
            busy_slots = result['calendars']['primary'].get('busy', [])
            
            return {
                "success": True,
                "is_free": len(busy_slots) == 0,
                "busy_slots": busy_slots
            }
        except HttpError as e:
            return {"success": False, "error": f"Google Calendar API error: {str(e)}"}
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def list_events(self, days: int = 7) -> list[dict]:
        try:
            if not self.service:
                return []
            
            now = datetime.utcnow()
            end = now + timedelta(days=days)
            
            result = self.service.events().list(
                calendarId='primary',
                timeMin=now.isoformat() + 'Z',
                timeMax=end.isoformat() + 'Z',
                singleEvents=True,
                orderBy='startTime'
            ).execute()
            
            events = []
            for event in result.get('items', []):
                start = event['start'].get('dateTime', event['start'].get('date'))
                end = event['end'].get('dateTime', event['end'].get('date'))
                
                attendees = []
                for att in event.get('attendees', []):
                    email = att.get('email', '')
                    if email and not att.get('self', False):
                        attendees.append(email)
                
                events.append({
                    "id": event.get('id'),
                    "title": event.get('summary', 'Untitled'),
                    "start": start,
                    "end": end,
                    "attendees": attendees,
                    "link": event.get('htmlLink', '')
                })
            
            return events
        except Exception:
            return []
    
    def create_event(self, title: str, start_time: str, end_time: str, attendees: list[str] = None) -> dict:
        try:
            if not self.service:
                return {"success": False, "error": "Google Calendar not authenticated"}
            
            event_body = {
                'summary': title,
                'start': {'dateTime': start_time, 'timeZone': 'UTC'},
                'end': {'dateTime': end_time, 'timeZone': 'UTC'},
            }
            
            if attendees:
                event_body['attendees'] = [{'email': e} for e in attendees]
            
            event = self.service.events().insert(
                calendarId='primary',
                body=event_body,
                sendUpdates='all'
            ).execute()
            
            result_attendees = []
            for att in event.get('attendees', []):
                email = att.get('email', '')
                if email:
                    result_attendees.append(email)
            
            return {
                "success": True,
                "id": event.get('id'),
                "title": event.get('summary'),
                "start": start_time,
                "end": end_time,
                "link": event.get('htmlLink', ''),
                "attendees": result_attendees
            }
        except HttpError as e:
            return {"success": False, "error": f"Failed to create event: {str(e)}"}
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def update_event(self, event_id: str, title: str = None, start_time: str = None,
                     end_time: str = None, attendees_to_add: list[str] = None) -> dict:
        """Update an existing event - add attendees, change time/title."""
        try:
            if not self.service:
                return {"success": False, "error": "Google Calendar not authenticated"}
            
            # Get existing event
            event = self.service.events().get(calendarId='primary', eventId=event_id).execute()
            
            # Update fields if provided
            if title:
                event['summary'] = title
            if start_time:
                event['start'] = {'dateTime': start_time, 'timeZone': 'UTC'}
            if end_time:
                event['end'] = {'dateTime': end_time, 'timeZone': 'UTC'}
            
            # Add attendees if provided
            if attendees_to_add:
                existing_attendees = event.get('attendees', [])
                for email in attendees_to_add:
                    # Check if attendee already exists
                    if not any(a.get('email') == email for a in existing_attendees):
                        existing_attendees.append({'email': email})
                event['attendees'] = existing_attendees
            
            # Update event
            updated_event = self.service.events().update(
                calendarId='primary',
                eventId=event_id,
                body=event,
                sendUpdates='all'
            ).execute()
            
            result_attendees = []
            for att in updated_event.get('attendees', []):
                email = att.get('email', '')
                if email:
                    result_attendees.append(email)
            
            return {
                "success": True,
                "id": updated_event.get('id'),
                "title": updated_event.get('summary'),
                "start": updated_event.get('start', {}).get('dateTime'),
                "end": updated_event.get('end', {}).get('dateTime'),
                "link": updated_event.get('htmlLink', ''),
                "attendees": result_attendees
            }
        except HttpError as e:
            return {"success": False, "error": f"Failed to update event: {str(e)}"}
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def get_upcoming_free_slots(self, date: str, duration_minutes: int = 60) -> list[dict]:
        try:
            if not self.service:
                return []
            
            try:
                parsed_date = date_parser.parse(date)
            except (ValueError, TypeError):
                return []
            
            local_tz = tz.tzlocal()
            
            day_start = parsed_date.replace(hour=9, minute=0, second=0, microsecond=0)
            day_end = parsed_date.replace(hour=18, minute=0, second=0, microsecond=0)
            
            day_start_utc = day_start.astimezone(tz.UTC)
            day_end_utc = day_end.astimezone(tz.UTC)
            
            body = {
                "timeMin": day_start_utc.isoformat().replace('+00:00', 'Z'),
                "timeMax": day_end_utc.isoformat().replace('+00:00', 'Z'),
                "items": [{"id": "primary"}]
            }
            
            result = self.service.freebusy().query(body=body).execute()
            busy_slots = result['calendars']['primary'].get('busy', [])
            
            free_slots = []
            current = day_start_utc
            slot_duration = timedelta(minutes=duration_minutes)
            
            while current + slot_duration <= day_end_utc:
                slot_end = current + slot_duration
                
                is_free = True
                for busy in busy_slots:
                    busy_start = datetime.fromisoformat(busy['start'].replace('Z', '+00:00'))
                    busy_end = datetime.fromisoformat(busy['end'].replace('Z', '+00:00'))
                    
                    if current < busy_end and slot_end > busy_start:
                        is_free = False
                        break
                
                if is_free:
                    free_slots.append({
                        "start": current.isoformat().replace('+00:00', 'Z'),
                        "end": slot_end.isoformat().replace('+00:00', 'Z')
                    })
                
                current += timedelta(hours=1)
            
            return free_slots
        except Exception:
            return []
