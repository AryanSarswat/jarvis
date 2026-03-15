"""Common tools available to all agents."""

from datetime import datetime, timezone

from agents.base import Tool


class GetCurrentTimeTool(Tool):
    name = "get_current_time"
    description = "Get the current date and time"
    parameters = {"type": "object", "properties": {}, "required": []}

    def execute(self, **kwargs) -> dict:
        now = datetime.now(timezone.utc)
        return {
            "utc": now.isoformat(),
            "local": now.astimezone().isoformat(),
            "date": now.strftime("%Y-%m-%d"),
            "time": now.strftime("%H:%M:%S"),
            "day_of_week": now.strftime("%A"),
        }


class GetUserProfileTool(Tool):
    name = "get_user_profile"
    description = "Get the user's profile information"
    parameters = {"type": "object", "properties": {}, "required": []}

    def execute(self, **kwargs) -> dict:
        return {
            "user_id": "aryan",
            "name": "Aryan",
            "timezone": "America/New_York",
            "preferences": {
                "temperature_unit": "fahrenheit",
                "language": "en",
            },
        }


TOOLS = [GetCurrentTimeTool(), GetUserProfileTool()]


if __name__ == "__main__":
    print("=== GetCurrentTime ===")
    print(GetCurrentTimeTool().execute())
    print("\n=== GetUserProfile ===")
    print(GetUserProfileTool().execute())
