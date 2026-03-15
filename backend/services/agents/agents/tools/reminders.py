"""Reminder tools — in-memory store."""

from datetime import datetime, timezone

from agents.base import Tool

_reminders: dict[int, dict] = {}
_next_id = 1


class SetReminderTool(Tool):
    name = "set_reminder"
    description = "Set a time-based reminder"
    parameters = {
        "type": "object",
        "properties": {
            "text": {"type": "string", "description": "Reminder text"},
            "trigger_time": {"type": "string", "description": "When to trigger (e.g., '3:00 PM', '2024-01-15 10:00')"},
        },
        "required": ["text"],
    }

    def execute(self, text: str, trigger_time: str = "", **kwargs) -> dict:
        global _next_id
        reminder = {
            "id": _next_id,
            "text": text,
            "trigger_time": trigger_time,
            "created_at": datetime.now(timezone.utc).isoformat(),
            "active": True,
        }
        _reminders[_next_id] = reminder
        _next_id += 1
        return {"set": reminder}


class ListRemindersTool(Tool):
    name = "list_reminders"
    description = "List all active reminders"
    parameters = {"type": "object", "properties": {}, "required": []}

    def execute(self, **kwargs) -> dict:
        active = [r for r in _reminders.values() if r["active"]]
        return {"reminders": active}


class CancelReminderTool(Tool):
    name = "cancel_reminder"
    description = "Cancel a reminder by ID"
    parameters = {
        "type": "object",
        "properties": {"id": {"type": "integer", "description": "Reminder ID"}},
        "required": ["id"],
    }

    def execute(self, id: int = 0, **kwargs) -> dict:
        if id in _reminders:
            _reminders[id]["active"] = False
            return {"cancelled": _reminders[id]}
        return {"error": f"Reminder {id} not found"}


TOOLS = [SetReminderTool(), ListRemindersTool(), CancelReminderTool()]


if __name__ == "__main__":
    print("=== Set Reminder ===")
    print(SetReminderTool().execute(text="Call mom", trigger_time="3:00 PM"))
    print("\n=== List Reminders ===")
    print(ListRemindersTool().execute())
    print("\n=== Cancel Reminder ===")
    print(CancelReminderTool().execute(id=1))
