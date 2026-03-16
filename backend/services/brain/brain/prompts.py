"""All prompt templates for the brain service."""

from pathlib import Path

_DIR = Path(__file__).parent / "prompts"


def _load(name: str) -> str:
    return (_DIR / name).read_text()


RAG_SYSTEM_PROMPT = _load("rag.md")
PLANNER_SYSTEM_PROMPT = _load("planner.md")
VERIFIER_PROMPT = _load("verifier.md")
RENDERER_PROMPT = _load("renderer.md")
