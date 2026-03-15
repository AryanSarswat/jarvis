"""Settings tools — config read/write."""

import json
from pathlib import Path

from agents.base import Tool

SETTINGS_FILE = Path("/tmp/jarvis_settings.json")

_defaults = {
    "temperature_unit": "fahrenheit",
    "language": "en",
    "tts_enabled": True,
    "tts_speed": 1.0,
    "personality": "jarvis",
}


def _load() -> dict:
    if SETTINGS_FILE.exists():
        return json.loads(SETTINGS_FILE.read_text())
    return dict(_defaults)


def _save(s: dict):
    SETTINGS_FILE.write_text(json.dumps(s, indent=2))


class GetSettingTool(Tool):
    name = "get_setting"
    description = "Get a JARVIS setting value"
    parameters = {
        "type": "object",
        "properties": {"key": {"type": "string", "description": "Setting key (empty for all)"}},
        "required": [],
    }

    def execute(self, key: str = "", **kwargs) -> dict:
        s = _load()
        if key:
            return {"key": key, "value": s.get(key, "not set")}
        return {"settings": s}


class UpdateSettingTool(Tool):
    name = "update_setting"
    description = "Update a JARVIS setting"
    parameters = {
        "type": "object",
        "properties": {
            "key": {"type": "string", "description": "Setting key"},
            "value": {"type": "string", "description": "New value"},
        },
        "required": ["key", "value"],
    }

    def execute(self, key: str, value: str = "", **kwargs) -> dict:
        s = _load()
        old = s.get(key)
        # Try to parse value as JSON for bools/numbers
        try:
            parsed = json.loads(value)
        except (json.JSONDecodeError, TypeError):
            parsed = value
        s[key] = parsed
        _save(s)
        return {"key": key, "old_value": old, "new_value": parsed}


TOOLS = [GetSettingTool(), UpdateSettingTool()]


if __name__ == "__main__":
    print("=== All Settings ===")
    print(GetSettingTool().execute())
    print("\n=== Get Language ===")
    print(GetSettingTool().execute(key="language"))
    print("\n=== Update Language ===")
    print(UpdateSettingTool().execute(key="language", value="fr"))
