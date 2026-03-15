"""User profile tools — JSON file storage."""

import json
from pathlib import Path

from agents.base import Tool

PROFILE_FILE = Path("/tmp/jarvis_profile.json")

_default_profile = {
    "name": "Aryan",
    "timezone": "America/New_York",
    "preferences": {
        "temperature_unit": "fahrenheit",
        "language": "en",
        "tts_enabled": True,
    },
}


def _load() -> dict:
    if PROFILE_FILE.exists():
        return json.loads(PROFILE_FILE.read_text())
    return dict(_default_profile)


def _save(p: dict):
    PROFILE_FILE.write_text(json.dumps(p, indent=2))


class GetProfileTool(Tool):
    name = "get_profile"
    description = "Get the user's profile information"
    parameters = {"type": "object", "properties": {}, "required": []}

    def execute(self, **kwargs) -> dict:
        return _load()


class UpdateProfileTool(Tool):
    name = "update_profile"
    description = "Update a profile section"
    parameters = {
        "type": "object",
        "properties": {
            "section": {"type": "string", "description": "Profile section to update"},
            "value": {"type": "string", "description": "New value (JSON string for complex values)"},
        },
        "required": ["section", "value"],
    }

    def execute(self, section: str, value: str = "", **kwargs) -> dict:
        profile = _load()
        try:
            parsed = json.loads(value)
        except (json.JSONDecodeError, TypeError):
            parsed = value
        profile[section] = parsed
        _save(profile)
        return {"updated": section, "value": parsed}


class GetPreferencesTool(Tool):
    name = "get_preferences"
    description = "Get user preferences"
    parameters = {"type": "object", "properties": {}, "required": []}

    def execute(self, **kwargs) -> dict:
        return _load().get("preferences", {})


TOOLS = [GetProfileTool(), UpdateProfileTool(), GetPreferencesTool()]


if __name__ == "__main__":
    print("=== Profile ===")
    print(GetProfileTool().execute())
    print("\n=== Preferences ===")
    print(GetPreferencesTool().execute())
    print("\n=== Update Name ===")
    print(UpdateProfileTool().execute(section="name", value="Test User"))
