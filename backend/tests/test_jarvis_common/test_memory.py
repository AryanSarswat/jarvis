"""Tests for jarvis_common.memory."""

from jarvis_common.memory import LongTermMemory, MediumTermMemory, ShortTermMemory


class TestShortTermMemory:
    def test_add_and_get_recent(self):
        mem = ShortTermMemory()
        mem.add({"role": "user", "content": "hello"})
        mem.add({"role": "assistant", "content": "hi"})
        recent = mem.get_recent(10)
        assert len(recent) == 2

    def test_get_recent_limit(self):
        mem = ShortTermMemory()
        for i in range(20):
            mem.add({"i": i})
        recent = mem.get_recent(5)
        assert len(recent) == 5
        assert recent[0]["i"] == 15

    def test_clear(self):
        mem = ShortTermMemory()
        mem.add({"data": "test"})
        mem.clear()
        assert mem.get_recent() == []


class TestMemoryStubs:
    def test_medium_term_instantiation(self):
        mem = MediumTermMemory()
        assert mem is not None

    def test_long_term_instantiation(self):
        mem = LongTermMemory()
        assert mem is not None
