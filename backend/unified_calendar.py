"""
Unified Calendar Service supporting both Google Calendar and Microsoft Outlook/Teams.
Auto-detects provider based on email domain or explicit selection.
"""

from google_calendar import GoogleCalendarService
from microsoft_calendar import MicrosoftCalendarService
from dotenv import load_dotenv
from datetime import datetime, timedelta
from dateutil import parser as date_parser
from dateutil import tz
import os
import re

load_dotenv()

# Email domains that typically indicate Microsoft/Outlook users
MICROSOFT_DOMAINS = ['outlook.com', 'hotmail.com', 'live.com', 'msn.com']


class UnifiedCalendarService:
    """
    Unified interface for both Google Calendar and Microsoft Outlook.
    
    For operations:
    - If user_email provided, detect provider based on domain
    - If no email, default to Google (for backward compatibility)
    - Teams meetings only supported on Microsoft provider
    """
    
    def __init__(self):
        self.google_service = GoogleCalendarService()
        self.microsoft_service = MicrosoftCalendarService()
        self.preferred_provider = os.getenv('DEFAULT_CALENDAR_PROVIDER', 'google')
    
    def _format_datetime(self, time_str: str) -> str:
        """Ensure time string is proper ISO 8601 format with Z suffix."""
        if not time_str:
            return None
        
        # If already ends with Z, return as-is
        if time_str.endswith('Z'):
            return time_str
        
        # Clean up the string - remove extra spaces
        time_str = time_str.strip()
        
        # If has timezone offset like +00:00, convert to Z
        if '+' in time_str or time_str.count('-') > 2:
            try:
                # Handle format like 2026-04-07T06:30:00+00:00
                dt = datetime.fromisoformat(time_str.replace('Z', '+00:00'))
                return dt.strftime('%Y-%m-%dT%H:%M:%SZ')
            except:
                pass
        
        # Try to parse with dateutil for natural language dates
        try:
            dt = date_parser.parse(time_str, fuzzy=True)
            return dt.strftime('%Y-%m-%dT%H:%M:%SZ')
        except:
            pass
        
        # Try common formats
        formats = [
            '%Y-%m-%d %H:%M',
            '%Y-%m-%dT%H:%M',
            '%Y-%m-%d %H:%M:%S',
            '%Y-%m-%dT%H:%M:%S',
            '%d %B %Y %H:%M',
            '%d %b %Y %H:%M',
            '%B %d, %Y %I:%M %p',
            '%b %d, %Y %I:%M %p',
            '%d/%m/%Y %H:%M',
            '%m/%d/%Y %I:%M %p',
        ]
        
        for fmt in formats:
            try:
                dt = datetime.strptime(time_str, fmt)
                return dt.strftime('%Y-%m-%dT%H:%M:%SZ')
            except:
                continue
        
        # Try ISO format as last resort
        try:
            dt = datetime.fromisoformat(time_str)
            return dt.strftime('%Y-%m-%dT%H:%M:%SZ')
        except:
            # Return original if can't parse
            return time_str
    
    def _get_provider(self, email: str = None, force_provider: str = None) -> str:
        """Determine which calendar provider to use."""
        if force_provider:
            return force_provider
        
        if email:
            domain = email.split('@')[-1].lower()
            if domain in MICROSOFT_DOMAINS or any(d in domain for d in ['microsoft', 'office365', 'outlook']):
                return 'microsoft'
        
        return self.preferred_provider
    
    def _get_service(self, provider: str):
        """Get the appropriate service instance."""
        if provider == 'microsoft':
            return self.microsoft_service
        return self.google_service
    
    def check_availability(self, start_time: str, end_time: str, email: str = None, 
                           provider: str = None) -> dict:
        """Check availability across specified provider."""
        target_provider = provider or self._get_provider(email)
        service = self._get_service(target_provider)
        
        # Format times properly
        formatted_start = self._format_datetime(start_time)
        formatted_end = self._format_datetime(end_time)
        
        result = service.check_availability(formatted_start, formatted_end)
        result['provider'] = target_provider
        return result
    
    def list_events(self, days: int = 7, email: str = None, provider: str = None) -> list[dict]:
        """List events from specified provider."""
        target_provider = provider or self._get_provider(email)
        service = self._get_service(target_provider)
        
        events = service.list_events(days)
        
        # Tag events with provider
        for event in events:
            event['provider'] = target_provider
        
        return events
    
    def create_event(self, title: str, start_time: str, end_time: str,
                     attendees: list[str] = None, is_teams_meeting: bool = False,
                     provider: str = None) -> dict:
        """
        Create an event on specified provider.
        
        If is_teams_meeting is True and provider is Microsoft, creates a Teams meeting.
        If provider is Google, Teams flag is ignored.
        """
        # Auto-detect provider from first attendee email if not specified
        if not provider and attendees:
            provider = self._get_provider(attendees[0])
        
        target_provider = provider or self.preferred_provider
        service = self._get_service(target_provider)
        
        # Format times properly
        formatted_start = self._format_datetime(start_time)
        formatted_end = self._format_datetime(end_time)
        
        if target_provider == 'microsoft':
            result = service.create_event(title, formatted_start, formatted_end, attendees, is_teams_meeting)
        else:
            result = service.create_event(title, formatted_start, formatted_end, attendees)
        
        result['provider'] = target_provider
        result['is_teams_meeting'] = is_teams_meeting and target_provider == 'microsoft'
        return result
    
    def update_event(self, event_id: str, title: str = None, start_time: str = None,
                     end_time: str = None, attendees_to_add: list[str] = None,
                     provider: str = None) -> dict:
        """Update an existing event - add attendees, change time/title."""
        target_provider = provider or self.preferred_provider
        service = self._get_service(target_provider)
        
        # Format times if provided
        formatted_start = self._format_datetime(start_time) if start_time else None
        formatted_end = self._format_datetime(end_time) if end_time else None
        
        result = service.update_event(
            event_id,
            title=title,
            start_time=formatted_start,
            end_time=formatted_end,
            attendees_to_add=attendees_to_add
        )
        
        result['provider'] = target_provider
        return result
    
    def get_upcoming_free_slots(self, date: str, duration_minutes: int = 60,
                                email: str = None, provider: str = None) -> list[dict]:
        """Find free slots on specified provider."""
        target_provider = provider or self._get_provider(email)
        service = self._get_service(target_provider)
        
        return service.get_upcoming_free_slots(date, duration_minutes)
    
    def get_provider_status(self) -> dict:
        """Check which calendar providers are authenticated."""
        try:
            google_auth = self.google_service.service is not None
        except:
            google_auth = False
            
        try:
            microsoft_auth = self.microsoft_service.access_token is not None
        except:
            microsoft_auth = False
        
        return {
            "google": {"authenticated": google_auth},
            "microsoft": {"authenticated": microsoft_auth}
        }
