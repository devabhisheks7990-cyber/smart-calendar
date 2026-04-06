"""
Calendar Agent with Groq API integration.
Uses manual tool calling via prompt-based function calling (more reliable with Groq).
"""

import json
import os
import re
from datetime import datetime
from typing import Any
from groq import Groq
from tools import TOOL_EXECUTOR


class CalendarAgent:
    def __init__(self):
        self.client = Groq(api_key=os.getenv('GROQ_API_KEY'))
        self.model = "llama-3.3-70b-versatile"
    
    def _build_system_prompt(self) -> str:
        today = datetime.now().strftime("%A, %B %d, %Y")
        now = datetime.now().strftime("%I:%M %p")
        
        return f"""You are an intelligent calendar assistant. Today's date is {today} and the current time is {now}.
You have access to the user's Google Calendar and Microsoft Outlook/Teams calendars.

AVAILABLE TOOLS:
1. list_events(days: int = 7) - List upcoming calendar events
2. check_availability(start_time: str, end_time: str) - Check if time slot is free
3. get_free_slots(date: str, duration_minutes: int = 60) - Find available time slots
4. create_event(title: str, start_time: str, end_time: str, attendees: list = None, is_teams_meeting: bool = false) - Create calendar event
5. update_event(event_id: str, title: str = None, start_time: str = None, end_time: str = None, attendees_to_add: list = None) - Update existing event
6. find_events_by_name(title_query: str) - Find all events matching a title (use when multiple events might match)

When you need to use a tool, output exactly:
TOOL: tool_name
ARGS: {{"param": "value", ...}}

Then wait for the result before continuing.

IMPORTANT TIMEZONE INSTRUCTIONS:
- The user may specify times in their local timezone (e.g., IST, EST, PST)
- You MUST convert all times to UTC (ISO 8601 format with Z suffix) before calling tools
- IST (India) = UTC+5:30, so subtract 5 hours 30 minutes from IST to get UTC
- For a 1-hour event: end_time = start_time + 1 hour

Example: If user says "12:00 PM IST", convert to "2026-04-07T06:30:00Z" for the API.

IMPORTANT - CREATE vs UPDATE:
- Use create_event for NEW events
- Use update_event when user asks to:
  - Add attendees to an existing event
  - Change time/title of an existing event
  - The user refers to an event by name that already exists

IMPORTANT - LISTING EVENTS:
- When you use list_events tool, DO NOT list the events in your text response
- The UI will display the events as cards automatically
- Just say: "You have several events on your calendar for the next 7 days. Below are the details:" and let the UI handle the display
- Then ask: "Let me know if you'd like to schedule a new event, update an existing one, or need help with anything else!"

IMPORTANT - HANDLING CONFLICTS:
- If check_availability shows the slot is NOT available, explicitly tell the user: "You are busy at that time. Here are alternative slots:"
- Always check availability before creating events if user mentions a specific time

IMPORTANT - MULTIPLE EVENTS WITH SAME NAME:
- When user says "Add attendee to the Team Sync meeting" and there are multiple "Team Sync" events:
1. Use find_events_by_name with title_query="Team Sync" to get all matching events
2. List them with their dates and ask user to specify which one
3. Wait for user to specify, then call update_event with the correct event_id

When updating an event:
1. First call list_events OR find_events_by_name to find the event and get its ID
2. If multiple events match, ask user to specify which one
3. Then call update_event with the event_id from the selected event

Example workflow for "add attendee to Team Sync":
TOOL: list_events
ARGS: {{"days": 7}}

Then after getting the Team Sync event ID:
TOOL: update_event
ARGS: {{"event_id": "abc123", "attendees_to_add": ["john@example.com"]}}

For Microsoft Teams meetings:
- If the user asks for a "Teams meeting", set is_teams_meeting=true in create_event
- Teams meetings automatically include a join link

Be conversational, helpful, and proactive. If a time slot is busy, suggest alternatives."""
    
    def _parse_tool_call(self, content: str) -> tuple[str, dict] | None:
        """Parse TOOL and ARGS from assistant response."""
        # Match TOOL: tool_name
        tool_match = re.search(r'TOOL:\s*(\w+)', content)
        if not tool_match:
            return None
        
        tool_name = tool_match.group(1)
        
        # Match ARGS: {...}
        args_match = re.search(r'ARGS:\s*(\{.*?\})', content, re.DOTALL)
        if not args_match:
            return None
        
        try:
            args = json.loads(args_match.group(1))
            return tool_name, args
        except json.JSONDecodeError:
            return None
    
    def run(self, user_message: str, history: list[dict]) -> dict:
        try:
            messages = [
                {"role": "system", "content": self._build_system_prompt()}
            ]
            
            # Add history
            for msg in history:
                messages.append({
                    "role": msg["role"],
                    "content": msg["content"]
                })
            
            # Add current user message
            messages.append({"role": "user", "content": user_message})
            
            steps = []
            max_iterations = 10
            iteration = 0
            
            while iteration < max_iterations:
                iteration += 1
                
                # Call Groq without tools (manual tool calling)
                response = self.client.chat.completions.create(
                    model=self.model,
                    messages=messages,
                    temperature=0.7
                )
                
                assistant_content = response.choices[0].message.content
                
                # Check for tool call
                tool_call = self._parse_tool_call(assistant_content)
                
                if tool_call:
                    tool_name, tool_args = tool_call
                    
                    # Add assistant message to history
                    messages.append({
                        "role": "assistant",
                        "content": assistant_content
                    })
                    
                    # Execute tool
                    executor = TOOL_EXECUTOR.get(tool_name)
                    if executor:
                        result = executor(tool_args)
                    else:
                        result = {"error": f"Unknown tool: {tool_name}"}
                    
                    steps.append({
                        "tool": tool_name,
                        "input": tool_args,
                        "output": result
                    })
                    
                    # Add tool result to conversation
                    messages.append({
                        "role": "user",
                        "content": f"Tool result: {json.dumps(result)}"
                    })
                else:
                    # No tool call - we're done
                    messages.append({
                        "role": "assistant",
                        "content": assistant_content
                    })
                    break
            
            # Get final response
            final_response = ""
            for msg in reversed(messages):
                if msg["role"] == "assistant":
                    # Remove any TOOL/ARGS lines from final output
                    content = msg["content"]
                    content = re.sub(r'TOOL:\s*\w+\s*ARGS:\s*\{.*?\}', '', content, flags=re.DOTALL)
                    final_response = content.strip()
                    break
            
            # Extract events from steps
            events = []
            for step in steps:
                output = step.get("output")
                if output is None:
                    continue
                    
                if step["tool"] == "create_event":
                    if isinstance(output, dict) and output.get("success"):
                        events.append({
                            "id": output.get("id"),
                            "title": output.get("title"),
                            "start": output.get("start"),
                            "end": output.get("end"),
                            "attendees": output.get("attendees", []),
                            "link": output.get("link", ""),
                            "teamsLink": output.get("teamsLink") if output.get("is_teams_meeting") else None,
                            "provider": output.get("provider", "google")
                        })
                elif step["tool"] == "list_events":
                    if isinstance(output, list):
                        events.extend(output)
                elif step["tool"] == "find_events_by_name":
                    if isinstance(output, list):
                        events.extend(output)
            
            return {
                "response": final_response or "I processed your request.",
                "steps": steps,
                "events": events
            }
            
        except Exception as e:
            return {
                "response": f"Sorry, I encountered an error: {str(e)}. Please try again.",
                "steps": [],
                "events": []
            }
