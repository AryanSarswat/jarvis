"""Tests for agents.tools.settings."""

from unittest.mock import patch

from agents.tools.settings import GetSettingTool, UpdateSettingTool


class TestSettingsTools:
    def test_get_all_defaults(self, tmp_path):
        tmp_file = tmp_path / "settings.json"
        with patch("agents.tools.settings.SETTINGS_FILE", tmp_file):
            result = GetSettingTool().execute()
            assert "settings" in result
            assert result["settings"]["language"] == "en"

    def test_get_specific_key(self, tmp_path):
        tmp_file = tmp_path / "settings.json"
        with patch("agents.tools.settings.SETTINGS_FILE", tmp_file):
            result = GetSettingTool().execute(key="language")
            assert result["key"] == "language"
            assert result["value"] == "en"

    def test_update_setting(self, tmp_path):
        tmp_file = tmp_path / "settings.json"
        with patch("agents.tools.settings.SETTINGS_FILE", tmp_file):
            result = UpdateSettingTool().execute(key="language", value="fr")
            assert result["new_value"] == "fr"

            result = GetSettingTool().execute(key="language")
            assert result["value"] == "fr"

    def test_update_json_value(self, tmp_path):
        tmp_file = tmp_path / "settings.json"
        with patch("agents.tools.settings.SETTINGS_FILE", tmp_file):
            result = UpdateSettingTool().execute(key="tts_enabled", value="false")
            assert result["new_value"] is False
