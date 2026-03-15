"""Calendar tools — local JSON store."""

import json
from datetime import datetime, timezone
from pathlib import Path

from agents.base import Tool

CALENDAR_FILE = Path("/tmp/jarvis_calendar.json")


def _load_events() -> list[dict]:
    if CALENDAR_FILE.exists():
        return json.loads(CALENDAR_FILE.read_text())
    return []


def _save_events(events: list[dict]):
    CALENDAR_FILE.write_text(json.dumps(events, indent=2))


class GetEventsTool(Tool):
    name = "get_events"
    description = "Get calendar events for a date range"
    parameters = {
        "type": "object",
        "properties": {"date_range": {"type": "string", "description": "Date or range (e.g., 'today', '2024-01-15')"}},
        "required": [],
    }

    def execute(self, date_range: str = "today", **kwargs) -> dict:
        events = _load_events()
        today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
        if date_range == "today":
            filtered = [e for e in events if e.get("date", "").startswith(today)]
        else:
            filtered = events
        return {"events": filtered, "date_range": date_range}


class CreateEventTool(Tool):
    name = "create_event"
    description = "Create a new calendar event"
    parameters = {
        "type": "object",
        "properties": {
            "title": {"type": "string", "description": "Event title"},
            "date": {"type": "string", "description": "Date (YYYY-MM-DD)"},
            "time": {"type": "string", "description": "Time (HH:MM)"},
            "duration": {"type": "string", "description": "Duration (e.g., '1h', '30m')"},
        },
        "required": ["title"],
    }

    def execute(self, title: str, date: str = "", time: str = "", duration: str = "1h", **kwargs) -> dict:
        events = _load_events()
        event = {
            "id": len(events) + 1,
            "title": title,
            "date": date or datetime.now(timezone.utc).strftime("%Y-%m-%d"),
            "time": time,
            "duration": duration,
            "created_at": datetime.now(timezone.utc).isoformat(),
        }
        events.append(event)
        _save_events(events)
        return {"created": event}


class CheckAvailabilityTool(Tool):
    name = "check_availability"
    description = "Check if a date is free"
    parameters = {
        "type": "object",
        "properties": {"date": {"type": "string", "description": "Date to check (YYYY-MM-DD)"}},
        "required": ["date"],
    }

    def execute(self, date: str, **kwargs) -> dict:
        events = _load_events()
        day_events = [e for e in events if e.get("date") == date]
        return {"date": date, "events": day_events, "is_free": len(day_events) == 0}


TOOLS = [GetEventsTool(), CreateEventTool(), CheckAvailabilityTool()]


if __name__ == "__main__":
    print("=== Create Event ===")
    print(CreateEventTool().execute(title="Team standup", date="2024-03-15", time="10:00"))
    print("\n=== Get Events ===")
    print(GetEventsTool().execute())
    print("\n=== Check Availability ===")
    print(CheckAvailabilityTool().execute(date="2024-03-15"))
