"""Tests for agents.tools.user_profile."""

from unittest.mock import patch

from agents.tools.user_profile import GetPreferencesTool, GetProfileTool, UpdateProfileTool


class TestUserProfileTools:
    def test_get_default_profile(self, tmp_path):
        tmp_file = tmp_path / "profile.json"
        with patch("agents.tools.user_profile.PROFILE_FILE", tmp_file):
            result = GetProfileTool().execute()
            assert result["name"] == "Aryan"
            assert result["timezone"] == "America/New_York"

    def test_update_profile(self, tmp_path):
        tmp_file = tmp_path / "profile.json"
        with patch("agents.tools.user_profile.PROFILE_FILE", tmp_file):
            result = UpdateProfileTool().execute(section="name", value="Bob")
            assert result["updated"] == "name"
            assert result["value"] == "Bob"

            result = GetProfileTool().execute()
            assert result["name"] == "Bob"

    def test_get_preferences(self, tmp_path):
        tmp_file = tmp_path / "profile.json"
        with patch("agents.tools.user_profile.PROFILE_FILE", tmp_file):
            result = GetPreferencesTool().execute()
            assert result["language"] == "en"
            assert result["tts_enabled"] is True
