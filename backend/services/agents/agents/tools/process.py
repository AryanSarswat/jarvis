"""Process monitoring tools — psutil."""

import psutil

from agents.base import Tool


class ListProcessesTool(Tool):
    name = "list_processes"
    description = "List top processes by CPU usage"
    parameters = {
        "type": "object",
        "properties": {"count": {"type": "integer", "description": "Number of processes to show", "default": 20}},
        "required": [],
    }

    def execute(self, count: int = 20, **kwargs) -> dict:
        procs = []
        for proc in psutil.process_iter(["pid", "name", "cpu_percent", "memory_percent"]):
            try:
                procs.append(proc.info)
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                pass
        procs.sort(key=lambda p: p.get("cpu_percent", 0) or 0, reverse=True)
        return {"processes": procs[:count]}


class GetSystemInfoTool(Tool):
    name = "get_system_info"
    description = "Get CPU, memory, and disk usage"
    parameters = {"type": "object", "properties": {}, "required": []}

    def execute(self, **kwargs) -> dict:
        cpu = psutil.cpu_percent(interval=0.5)
        mem = psutil.virtual_memory()
        disk = psutil.disk_usage("/")
        return {
            "cpu_percent": cpu,
            "memory": {"total_gb": round(mem.total / 1e9, 1), "used_percent": mem.percent},
            "disk": {"total_gb": round(disk.total / 1e9, 1), "used_percent": round(disk.percent, 1)},
        }


TOOLS = [ListProcessesTool(), GetSystemInfoTool()]


if __name__ == "__main__":
    print("=== System Info ===")
    print(GetSystemInfoTool().execute())
    print("\n=== Top 5 Processes ===")
    print(ListProcessesTool().execute(count=5))
