"""Task management tools — in-memory store."""

import json
from datetime import datetime, timezone
from pathlib import Path

from agents.base import Tool

TASKS_FILE = Path("/tmp/jarvis_tasks.json")


def _load_tasks() -> list[dict]:
    if TASKS_FILE.exists():
        return json.loads(TASKS_FILE.read_text())
    return []


def _save_tasks(tasks: list[dict]):
    TASKS_FILE.write_text(json.dumps(tasks, indent=2))


class CreateTaskTool(Tool):
    name = "create_task"
    description = "Create a new to-do task"
    parameters = {
        "type": "object",
        "properties": {
            "title": {"type": "string", "description": "Task title"},
            "priority": {"type": "integer", "description": "Priority (1=highest)", "default": 1},
        },
        "required": ["title"],
    }

    def execute(self, title: str, priority: int = 1, **kwargs) -> dict:
        tasks = _load_tasks()
        task = {
            "id": len(tasks) + 1,
            "title": title,
            "priority": priority,
            "completed": False,
            "created_at": datetime.now(timezone.utc).isoformat(),
        }
        tasks.append(task)
        _save_tasks(tasks)
        return {"created": task}


class ListTasksTool(Tool):
    name = "list_tasks"
    description = "List all active tasks"
    parameters = {"type": "object", "properties": {}, "required": []}

    def execute(self, **kwargs) -> dict:
        tasks = _load_tasks()
        active = [t for t in tasks if not t["completed"]]
        active.sort(key=lambda t: t["priority"])
        return {"tasks": active, "total": len(tasks), "active": len(active)}


class CompleteTaskTool(Tool):
    name = "complete_task"
    description = "Mark a task as completed"
    parameters = {
        "type": "object",
        "properties": {"id": {"type": "integer", "description": "Task ID to complete"}},
        "required": ["id"],
    }

    def execute(self, id: int = 0, **kwargs) -> dict:
        tasks = _load_tasks()
        for t in tasks:
            if t["id"] == id:
                t["completed"] = True
                _save_tasks(tasks)
                return {"completed": t}
        return {"error": f"Task {id} not found"}


TOOLS = [CreateTaskTool(), ListTasksTool(), CompleteTaskTool()]


if __name__ == "__main__":
    print("=== Create Task ===")
    print(CreateTaskTool().execute(title="Buy groceries", priority=2))
    print("\n=== List Tasks ===")
    print(ListTasksTool().execute())
    print("\n=== Complete Task ===")
    print(CompleteTaskTool().execute(id=1))
