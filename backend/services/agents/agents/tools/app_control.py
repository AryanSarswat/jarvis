"""Application control tools — subprocess."""

import platform
import subprocess

from agents.base import Tool


class OpenAppTool(Tool):
    name = "open_app"
    description = "Open an application"
    parameters = {
        "type": "object",
        "properties": {"name": {"type": "string", "description": "Application name"}},
        "required": ["name"],
    }

    def execute(self, name: str, **kwargs) -> dict:
        system = platform.system()
        try:
            if system == "Darwin":
                subprocess.Popen(["open", "-a", name], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            elif system == "Linux":
                subprocess.Popen([name], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            else:
                return {"error": f"Unsupported platform: {system}"}
            return {"opened": name}
        except Exception as e:
            return {"error": str(e)}


class CloseAppTool(Tool):
    name = "close_app"
    description = "Close an application"
    parameters = {
        "type": "object",
        "properties": {"name": {"type": "string", "description": "Application name"}},
        "required": ["name"],
    }

    def execute(self, name: str, **kwargs) -> dict:
        system = platform.system()
        try:
            if system == "Darwin":
                subprocess.run(["osascript", "-e", f'quit app "{name}"'], capture_output=True, timeout=5)
            elif system == "Linux":
                subprocess.run(["pkill", "-f", name], capture_output=True, timeout=5)
            return {"closed": name}
        except Exception as e:
            return {"error": str(e)}


class ListRunningAppsTool(Tool):
    name = "list_running_apps"
    description = "List running applications"
    parameters = {"type": "object", "properties": {}, "required": []}

    def execute(self, **kwargs) -> dict:
        system = platform.system()
        try:
            if system == "Darwin":
                script = 'tell application "System Events" to get name of every process whose background only is false'
                result = subprocess.run(
                    ["osascript", "-e", script],
                    capture_output=True,
                    text=True,
                    timeout=5,
                )
                apps = [a.strip() for a in result.stdout.split(",")]
            else:
                import psutil

                apps = list(set(p.name() for p in psutil.process_iter(["name"])))[:30]
            return {"apps": apps}
        except Exception as e:
            return {"error": str(e)}


TOOLS = [OpenAppTool(), CloseAppTool(), ListRunningAppsTool()]


if __name__ == "__main__":
    print("=== List Running Apps ===")
    print(ListRunningAppsTool().execute())
