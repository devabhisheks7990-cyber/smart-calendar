"""
Tool definitions and executor for the calendar agent.
Supports both Google Calendar and Microsoft Outlook/Teams.
Tools defined in OpenAI-compatible JSON schema format for Groq API.
"""

from unified_calendar import UnifiedCalendarService


TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "check_availability",
            "description": "Check if the user is free during a specific time range on their calendar",
            "parameters": {
                "type": "object",
                "properties": {
                    "start_time": {
                        "type": "string",
                        "description": "Start time in ISO 8601 format (e.g., '2025-04-10T14:00:00Z')"
                    },
                    "end_time": {
                        "type": "string",
                        "description": "End time in ISO 8601 format (e.g., '2025-04-10T15:00:00Z')"
                    },
                    "provider": {
                        "type": "string",
                        "enum": ["google", "microsoft"],
                        "description": "Calendar provider to check (auto-detected if not specified)"
                    }
                },
                "required": ["start_time", "end_time"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "list_events",
            "description": "List the user's upcoming calendar events from Google Calendar or Outlook",
            "parameters": {
                "type": "object",
                "properties": {
                    "days": {
                        "type": "integer",
                        "description": "Number of days to look ahead (default: 7)",
                        "default": 7
                    },
                    "provider": {
                        "type": "string",
                        "enum": ["google", "microsoft"],
                        "description": "Calendar provider (auto-detected if not specified)"
                    }
                }
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "create_event",
            "description": "Create a new calendar event and send invites to attendees via Google Calendar or Outlook",
            "parameters": {
                "type": "object",
                "properties": {
                    "title": {
                        "type": "string",
                        "description": "Event title or summary"
                    },
                    "start_time": {
                        "type": "string",
                        "description": "Start time in ISO 8601 format"
                    },
                    "end_time": {
                        "type": "string",
                        "description": "End time in ISO 8601 format"
                    },
                    "attendees": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": "List of attendee email addresses (optional)"
                    },
                    "is_teams_meeting": {
                        "type": "boolean",
                        "description": "If true and using Microsoft provider, create a Teams meeting with a join link",
                        "default": False
                    },
                    "provider": {
                        "type": "string",
                        "enum": ["google", "microsoft"],
                        "description": "Calendar provider (auto-detected from attendee emails if not specified)"
                    }
                },
                "required": ["title", "start_time", "end_time"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "update_event",
            "description": "Update an existing calendar event - add attendees, change time, or modify title. Use when user asks to modify an existing event.",
            "parameters": {
                "type": "object",
                "properties": {
                    "event_id": {
                        "type": "string",
                        "description": "The ID of the event to update (from list_events or create_event response)"
                    },
                    "title": {
                        "type": "string",
                        "description": "New event title (optional - only provide if changing)"
                    },
                    "start_time": {
                        "type": "string",
                        "description": "New start time in ISO 8601 format (optional - only provide if changing)"
                    },
                    "end_time": {
                        "type": "string",
                        "description": "New end time in ISO 8601 format (optional - only provide if changing)"
                    },
                    "attendees_to_add": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": "List of email addresses to add as attendees (optional)"
                    },
                    "provider": {
                        "type": "string",
                        "enum": ["google", "microsoft"],
                        "description": "Calendar provider (auto-detected if not specified)"
                    }
                },
                "required": ["event_id"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "find_events_by_name",
            "description": "Find all events matching a specific title/name. Use when user refers to an event by name but you're not sure which one, or when multiple events might have the same name.",
            "parameters": {
                "type": "object",
                "properties": {
                    "title_query": {
                        "type": "string",
                        "description": "The event title or partial title to search for"
                    },
                    "provider": {
                        "type": "string",
                        "enum": ["google", "microsoft"],
                        "description": "Calendar provider (auto-detected if not specified)"
                    }
                },
                "required": ["title_query"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_free_slots",
            "description": "Find available free time slots on a given day across the user's calendar",
            "parameters": {
                "type": "object",
                "properties": {
                    "date": {
                        "type": "string",
                        "description": "Date to check (e.g., '2025-04-10' or 'next Tuesday')"
                    },
                    "duration_minutes": {
                        "type": "integer",
                        "description": "Desired meeting duration in minutes (default: 60)",
                        "default": 60
                    },
                    "provider": {
                        "type": "string",
                        "enum": ["google", "microsoft"],
                        "description": "Calendar provider (auto-detected if not specified)"
                    }
                },
                "required": ["date"]
            }
        }
    }
]


calendar_service = UnifiedCalendarService()


def execute_check_availability(params: dict) -> dict:
    return calendar_service.check_availability(
        params["start_time"],
        params["end_time"],
        provider=params.get("provider")
    )


def execute_list_events(params: dict) -> list:
    days = params.get("days", 7)
    return calendar_service.list_events(days, provider=params.get("provider"))


def execute_create_event(params: dict) -> dict:
    return calendar_service.create_event(
        params["title"],
        params["start_time"],
        params["end_time"],
        params.get("attendees", []),
        is_teams_meeting=params.get("is_teams_meeting", False),
        provider=params.get("provider")
    )


def execute_update_event(params: dict) -> dict:
    return calendar_service.update_event(
        params["event_id"],
        title=params.get("title"),
        start_time=params.get("start_time"),
        end_time=params.get("end_time"),
        attendees_to_add=params.get("attendees_to_add", []),
        provider=params.get("provider")
    )


def execute_find_events_by_name(params: dict) -> list:
    title_query = params.get("title_query", "").lower()
    all_events = calendar_service.list_events(days=30, provider=params.get("provider"))
    matching = [e for e in all_events if title_query in e.get("title", "").lower()]
    return matching


def execute_get_free_slots(params: dict) -> list:
    return calendar_service.get_upcoming_free_slots(
        params["date"],
        params.get("duration_minutes", 60),
        provider=params.get("provider")
    )


TOOL_EXECUTOR = {
    "check_availability": execute_check_availability,
    "list_events": execute_list_events,
    "create_event": execute_create_event,
    "update_event": execute_update_event,
    "get_free_slots": execute_get_free_slots,
    "find_events_by_name": execute_find_events_by_name
}
