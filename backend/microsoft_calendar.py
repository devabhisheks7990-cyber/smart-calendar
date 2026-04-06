"""
Microsoft Outlook Calendar and Teams API service wrapper.
"""

import requests
import json
import msal
from datetime import datetime, timedelta
from dateutil import parser as date_parser
from dateutil import tz
from dotenv import load_dotenv
import os

load_dotenv()

GRAPH_API_BASE = "https://graph.microsoft.com/v1.0"


class MicrosoftCalendarService:
    def __init__(self):
        self.client_id = os.getenv('MICROSOFT_CLIENT_ID')
        self.tenant_id = os.getenv('MICROSOFT_TENANT_ID', 'common')
        self.token_path = os.getenv('MICROSOFT_TOKEN_PATH', './microsoft_token.json')
        self.access_token = self._get_access_token()
    
    def _get_access_token(self):
        """Get valid access token, refreshing if necessary."""
        if not os.path.exists(self.token_path):
            return None
        
        with open(self.token_path, 'r') as f:
            token_data = json.load(f)
        
        # Try to use cached token if not expired
        # In production, check expiration properly
        return token_data.get('access_token')
    
    def _make_request(self, method, endpoint, data=None, params=None):
        """Make authenticated request to Microsoft Graph API."""
        if not self.access_token:
            return {"success": False, "error": "Microsoft not authenticated. Run auth_microsoft.py first."}
        
        url = f"{GRAPH_API_BASE}{endpoint}"
        headers = {
            'Authorization': f'Bearer {self.access_token}',
            'Content-Type': 'application/json'
        }
        
        try:
            if method == 'GET':
                response = requests.get(url, headers=headers, params=params)
            elif method == 'POST':
                response = requests.post(url, headers=headers, json=data)
            else:
                return {"success": False, "error": f"Unsupported method: {method}"}
            
            if response.status_code == 401:
                return {"success": False, "error": "Token expired. Run auth_microsoft.py again."}
            
            response.raise_for_status()
            return {"success": True, "data": response.json()}
        except requests.exceptions.RequestException as e:
            return {"success": False, "error": str(e)}
    
    def check_availability(self, start_time: str, end_time: str) -> dict:
        """Check if user is free during specific time range."""
        try:
            if not self.access_token:
                return {"success": False, "error": "Microsoft not authenticated"}
            
            # Get schedule using Microsoft Graph getSchedule endpoint
            endpoint = "/me/calendar/getSchedule"
            
            body = {
                "schedules": ["me"],
                "startTime": {"dateTime": start_time, "timeZone": "UTC"},
                "endTime": {"dateTime": end_time, "timeZone": "UTC"},
                "availabilityViewInterval": 60
            }
            
            result = self._make_request('POST', endpoint, data=body)
            
            if not result["success"]:
                return result
            
            schedule_data = result["data"]
            availability_view = schedule_data.get("value", [{}])[0].get("availabilityView", "")
            
            # availabilityView is a string where each char represents 60 min: 0=free, 1=tentative, 2=busy, 3=OOF, 4=working elsewhere
            busy_slots = []
            for i, status in enumerate(availability_view):
                if status in ['2', '3']:  # busy or OOF
                    slot_start = datetime.fromisoformat(start_time.replace('Z', '+00:00')) + timedelta(minutes=i*60)
                    slot_end = slot_start + timedelta(minutes=60)
                    busy_slots.append({
                        "start": slot_start.isoformat().replace('+00:00', 'Z'),
                        "end": slot_end.isoformat().replace('+00:00', 'Z')
                    })
            
            is_free = all(s == '0' for s in availability_view)
            
            return {
                "success": True,
                "is_free": is_free,
                "busy_slots": busy_slots
            }
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def list_events(self, days: int = 7) -> list[dict]:
        """List upcoming events from Outlook Calendar."""
        try:
            if not self.access_token:
                return []
            
            now = datetime.utcnow()
            end = now + timedelta(days=days)
            
            params = {
                'startDateTime': now.isoformat() + 'Z',
                'endDateTime': end.isoformat() + 'Z',
                '$orderby': 'start/dateTime',
                '$select': 'id,subject,start,end,attendees,onlineMeeting,bodyPreview'
            }
            
            result = self._make_request('GET', '/me/calendar/events', params=params)
            
            if not result["success"]:
                return []
            
            events = []
            for event in result["data"].get("value", []):
                start = event.get('start', {}).get('dateTime', '')
                if event.get('start', {}).get('timeZone') != 'UTC':
                    start = start + 'Z' if not start.endswith('Z') else start
                
                attendees = []
                for att in event.get('attendees', []):
                    email = att.get('emailAddress', {}).get('address', '')
                    if email:
                        attendees.append(email)
                
                events.append({
                    "id": event.get('id'),
                    "title": event.get('subject', 'Untitled'),
                    "start": start,
                    "end": event.get('end', {}).get('dateTime', ''),
                    "attendees": attendees,
                    "link": event.get('webLink', ''),
                    "isTeamsMeeting": event.get('onlineMeeting') is not None
                })
            
            return events
        except Exception:
            return []
    
    def create_event(self, title: str, start_time: str, end_time: str, 
                     attendees: list[str] = None, is_teams_meeting: bool = False) -> dict:
        """Create an event in Outlook Calendar with optional Teams meeting."""
        try:
            if not self.access_token:
                return {"success": False, "error": "Microsoft not authenticated"}
            
            # Parse times
            start_dt = datetime.fromisoformat(start_time.replace('Z', '+00:00'))
            end_dt = datetime.fromisoformat(end_time.replace('Z', '+00:00'))
            
            event_body = {
                "subject": title,
                "start": {
                    "dateTime": start_dt.strftime('%Y-%m-%dT%H:%M:%S'),
                    "timeZone": "UTC"
                },
                "end": {
                    "dateTime": end_dt.strftime('%Y-%m-%dT%H:%M:%S'),
                    "timeZone": "UTC"
                }
            }
            
            if attendees:
                event_body["attendees"] = [
                    {
                        "emailAddress": {"address": email},
                        "type": "required"
                    }
                    for email in attendees
                ]
            
            if is_teams_meeting:
                event_body["isOnlineMeeting"] = True
                event_body["onlineMeetingProvider"] = "teamsForBusiness"
            
            result = self._make_request('POST', '/me/calendar/events', data=event_body)
            
            if not result["success"]:
                return result
            
            event_data = result["data"]
            
            return {
                "success": True,
                "id": event_data.get('id'),
                "title": event_data.get('subject'),
                "start": start_time,
                "end": end_time,
                "link": event_data.get('webLink', ''),
                "attendees": attendees or [],
                "teamsLink": event_data.get('onlineMeeting', {}).get('joinUrl') if is_teams_meeting else None
            }
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def update_event(self, event_id: str, title: str = None, start_time: str = None,
                     end_time: str = None, attendees_to_add: list[str] = None) -> dict:
        """Update an existing Outlook event - add attendees, change time/title."""
        try:
            if not self.access_token:
                return {"success": False, "error": "Microsoft not authenticated"}
            
            # Get existing event
            endpoint = f"/me/calendar/events/{event_id}"
            get_result = self._make_request('GET', endpoint)
            
            if not get_result["success"]:
                return get_result
            
            event = get_result["data"]
            
            # Update fields if provided
            if title:
                event['subject'] = title
            if start_time:
                event['start'] = {'dateTime': start_time, 'timeZone': 'UTC'}
            if end_time:
                event['end'] = {'dateTime': end_time, 'timeZone': 'UTC'}
            
            # Add attendees if provided
            if attendees_to_add:
                existing_attendees = event.get('attendees', [])
                for email in attendees_to_add:
                    # Check if attendee already exists
                    if not any(a.get('emailAddress', {}).get('address') == email for a in existing_attendees):
                        existing_attendees.append({
                            'emailAddress': {'address': email},
                            'type': 'required'
                        })
                event['attendees'] = existing_attendees
            
            # Update event
            update_result = self._make_request('PATCH', endpoint, data=event)
            
            if not update_result["success"]:
                return update_result
            
            updated_event = update_result["data"]
            
            attendees = []
            for att in updated_event.get('attendees', []):
                email = att.get('emailAddress', {}).get('address', '')
                if email:
                    attendees.append(email)
            
            return {
                "success": True,
                "id": updated_event.get('id'),
                "title": updated_event.get('subject'),
                "start": updated_event.get('start', {}).get('dateTime'),
                "end": updated_event.get('end', {}).get('dateTime'),
                "link": updated_event.get('webLink', ''),
                "attendees": attendees
            }
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def get_upcoming_free_slots(self, date: str, duration_minutes: int = 60) -> list[dict]:
        """Find available time slots on a given day in Outlook Calendar."""
        try:
            if not self.access_token:
                return []
            
            try:
                parsed_date = date_parser.parse(date)
            except (ValueError, TypeError):
                return []
            
            local_tz = tz.tzlocal()
            
            # 9 AM to 6 PM
            day_start = parsed_date.replace(hour=9, minute=0, second=0, microsecond=0)
            day_end = parsed_date.replace(hour=18, minute=0, second=0, microsecond=0)
            
            # Check availability
            start_utc = day_start.astimezone(tz.UTC).isoformat().replace('+00:00', 'Z')
            end_utc = day_end.astimezone(tz.UTC).isoformat().replace('+00:00', 'Z')
            
            availability = self.check_availability(start_utc, end_utc)
            
            if not availability.get("success"):
                return []
            
            busy_slots = availability.get("busy_slots", [])
            
            # Generate 1-hour slots
            free_slots = []
            current = day_start.astimezone(tz.UTC)
            slot_duration = timedelta(minutes=duration_minutes)
            day_end_utc = day_end.astimezone(tz.UTC)
            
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
