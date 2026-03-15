"""File operations tools — sandboxed to allowed directories."""

from pathlib import Path

from agents.base import Tool

ALLOWED_DIRS = [Path.home(), Path("/tmp")]


def _is_allowed(path: str) -> bool:
    p = Path(path).resolve()
    return any(p.is_relative_to(d) for d in ALLOWED_DIRS)


class ReadFileTool(Tool):
    name = "read_file"
    description = "Read a file's contents"
    parameters = {
        "type": "object",
        "properties": {"path": {"type": "string", "description": "File path"}},
        "required": ["path"],
    }

    def execute(self, path: str, **kwargs) -> dict:
        if not _is_allowed(path):
            return {"error": "Access denied: path outside allowed directories"}
        p = Path(path)
        if not p.exists():
            return {"error": f"File not found: {path}"}
        try:
            content = p.read_text()[:10000]
            return {"path": path, "content": content, "size": p.stat().st_size}
        except Exception as e:
            return {"error": str(e)}


class WriteFileTool(Tool):
    name = "write_file"
    description = "Write content to a file"
    parameters = {
        "type": "object",
        "properties": {
            "path": {"type": "string", "description": "File path"},
            "content": {"type": "string", "description": "Content to write"},
        },
        "required": ["path", "content"],
    }

    def execute(self, path: str, content: str, **kwargs) -> dict:
        if not _is_allowed(path):
            return {"error": "Access denied: path outside allowed directories"}
        try:
            p = Path(path)
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(content)
            return {"path": path, "written": len(content)}
        except Exception as e:
            return {"error": str(e)}


class ListDirectoryTool(Tool):
    name = "list_directory"
    description = "List directory contents"
    parameters = {
        "type": "object",
        "properties": {"path": {"type": "string", "description": "Directory path"}},
        "required": [],
    }

    def execute(self, path: str = ".", **kwargs) -> dict:
        if not _is_allowed(path):
            return {"error": "Access denied: path outside allowed directories"}
        p = Path(path)
        if not p.is_dir():
            return {"error": f"Not a directory: {path}"}
        entries = []
        for item in sorted(p.iterdir())[:100]:
            kind = "dir" if item.is_dir() else "file"
            size = item.stat().st_size if item.is_file() else 0
            entries.append({"name": item.name, "type": kind, "size": size})
        return {"path": path, "entries": entries}


class SearchFilesTool(Tool):
    name = "search_files"
    description = "Search for files by glob pattern"
    parameters = {
        "type": "object",
        "properties": {
            "pattern": {"type": "string", "description": "Glob pattern (e.g., '*.py')"},
            "path": {"type": "string", "description": "Directory to search in"},
        },
        "required": ["pattern"],
    }

    def execute(self, pattern: str, path: str = ".", **kwargs) -> dict:
        if not _is_allowed(path):
            return {"error": "Access denied: path outside allowed directories"}
        p = Path(path)
        matches = [str(m) for m in p.rglob(pattern)][:50]
        return {"pattern": pattern, "path": path, "matches": matches}


TOOLS = [ReadFileTool(), WriteFileTool(), ListDirectoryTool(), SearchFilesTool()]


if __name__ == "__main__":
    import tempfile

    print("=== List Directory (/tmp) ===")
    print(ListDirectoryTool().execute(path=tempfile.gettempdir()))
    print("\n=== Write File ===")
    test_path = f"{tempfile.gettempdir()}/jarvis_demo.txt"
    print(WriteFileTool().execute(path=test_path, content="Hello from JARVIS"))
    print("\n=== Read File ===")
    print(ReadFileTool().execute(path=test_path))
