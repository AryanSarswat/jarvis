"""Tests for agents.tools.calendar."""

from unittest.mock import patch

from agents.tools.calendar import CheckAvailabilityTool, CreateEventTool, GetEventsTool


class TestCalendarTools:
    def test_create_event(self, tmp_path):
        tmp_file = tmp_path / "calendar.json"
        with patch("agents.tools.calendar.CALENDAR_FILE", tmp_file):
            result = CreateEventTool().execute(title="Meeting", date="2024-03-15", time="10:00")
            assert "created" in result
            assert result["created"]["title"] == "Meeting"

    def test_get_events(self, tmp_path):
        tmp_file = tmp_path / "calendar.json"
        with patch("agents.tools.calendar.CALENDAR_FILE", tmp_file):
            result = GetEventsTool().execute(date_range="today")
            assert "events" in result
            assert result["events"] == []

    def test_check_availability(self, tmp_path):
        tmp_file = tmp_path / "calendar.json"
        with patch("agents.tools.calendar.CALENDAR_FILE", tmp_file):
            result = CheckAvailabilityTool().execute(date="2024-03-15")
            assert result["is_free"] is True

            CreateEventTool().execute(title="Meeting", date="2024-03-15")
            result = CheckAvailabilityTool().execute(date="2024-03-15")
            assert result["is_free"] is False
