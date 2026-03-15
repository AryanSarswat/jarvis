"""Obsidian vault tools — file I/O."""

from pathlib import Path

from agents.base import Tool

VAULT_PATH = Path.home() / "obsidian"


def _vault() -> Path:
    VAULT_PATH.mkdir(exist_ok=True)
    return VAULT_PATH


class ReadNoteTool(Tool):
    name = "read_note"
    description = "Read a note from the Obsidian vault"
    parameters = {
        "type": "object",
        "properties": {"title": {"type": "string", "description": "Note title (without .md)"}},
        "required": ["title"],
    }

    def execute(self, title: str, **kwargs) -> dict:
        p = _vault() / f"{title}.md"
        if not p.exists():
            return {"error": f"Note not found: {title}"}
        return {"title": title, "content": p.read_text()[:10000]}


class WriteNoteTool(Tool):
    name = "write_note"
    description = "Write or update an Obsidian note"
    parameters = {
        "type": "object",
        "properties": {
            "title": {"type": "string", "description": "Note title"},
            "content": {"type": "string", "description": "Note content in markdown"},
        },
        "required": ["title", "content"],
    }

    def execute(self, title: str, content: str, **kwargs) -> dict:
        p = _vault() / f"{title}.md"
        p.write_text(content)
        return {"title": title, "written": len(content)}


class SearchNotesTool(Tool):
    name = "search_notes"
    description = "Search notes by content"
    parameters = {
        "type": "object",
        "properties": {"query": {"type": "string", "description": "Search query"}},
        "required": ["query"],
    }

    def execute(self, query: str, **kwargs) -> dict:
        results = []
        for f in _vault().rglob("*.md"):
            text = f.read_text()
            if query.lower() in text.lower():
                results.append({"title": f.stem, "preview": text[:200]})
        return {"query": query, "results": results[:20]}


class ListNotesTool(Tool):
    name = "list_notes"
    description = "List all notes in the vault"
    parameters = {"type": "object", "properties": {}, "required": []}

    def execute(self, **kwargs) -> dict:
        notes = [{"title": f.stem, "size": f.stat().st_size} for f in _vault().rglob("*.md")]
        return {"notes": notes[:100]}


TOOLS = [ReadNoteTool(), WriteNoteTool(), SearchNotesTool(), ListNotesTool()]


if __name__ == "__main__":
    print("=== Write Note ===")
    print(WriteNoteTool().execute(title="demo_note", content="# Demo\nThis is a test note."))
    print("\n=== Read Note ===")
    print(ReadNoteTool().execute(title="demo_note"))
    print("\n=== List Notes ===")
    print(ListNotesTool().execute())
    print("\n=== Search Notes ===")
    print(SearchNotesTool().execute(query="demo"))
