"""Tests for agents.tools.reminders."""

import agents.tools.reminders as rem_mod
from agents.tools.reminders import CancelReminderTool, ListRemindersTool, SetReminderTool


class TestReminderTools:
    def setup_method(self):
        rem_mod._reminders.clear()
        rem_mod._next_id = 1

    def test_set_reminder(self):
        result = SetReminderTool().execute(text="Call mom", trigger_time="3:00 PM")
        assert "set" in result
        assert result["set"]["text"] == "Call mom"
        assert result["set"]["id"] == 1

    def test_list_reminders(self):
        SetReminderTool().execute(text="R1")
        SetReminderTool().execute(text="R2")
        result = ListRemindersTool().execute()
        assert len(result["reminders"]) == 2

    def test_cancel_reminder(self):
        SetReminderTool().execute(text="R1")
        result = CancelReminderTool().execute(id=1)
        assert "cancelled" in result
        assert result["cancelled"]["active"] is False

        result = ListRemindersTool().execute()
        assert len(result["reminders"]) == 0

    def test_cancel_invalid_id(self):
        result = CancelReminderTool().execute(id=999)
        assert "error" in result
