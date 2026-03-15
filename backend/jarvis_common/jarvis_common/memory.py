"""Memory stubs — contracts only for Phase 1."""

from __future__ import annotations


class ShortTermMemory:
    """In-conversation context. Stub for Phase 1."""

    def __init__(self):
        self._store: list[dict] = []

    def add(self, entry: dict):
        self._store.append(entry)

    def get_recent(self, n: int = 10) -> list[dict]:
        return self._store[-n:]

    def clear(self):
        self._store.clear()


class MediumTermMemory:
    """Cross-conversation summaries. Stub for Phase 1."""

    pass


class LongTermMemory:
    """Persistent knowledge. Stub for Phase 1."""

    pass


if __name__ == "__main__":
    mem = ShortTermMemory()
    mem.add({"role": "user", "content": "Hello"})
    mem.add({"role": "assistant", "content": "Hi there!"})
    print(f"Recent: {mem.get_recent(10)}")
    mem.clear()
    print(f"After clear: {mem.get_recent()}")
