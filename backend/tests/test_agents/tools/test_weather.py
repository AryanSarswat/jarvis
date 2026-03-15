"""Tests for agents.tools.weather."""

import os
from unittest.mock import patch

from agents.tools.weather import GetCurrentWeatherTool, GetForecastTool


class TestGetCurrentWeatherTool:
    def test_no_api_key(self):
        with patch.dict(os.environ, {}, clear=True):
            os.environ.pop("OPENWEATHERMAP_API_KEY", None)
            result = GetCurrentWeatherTool().execute(location="NYC")
        assert "error" in result
        assert result["location"] == "NYC"

    def test_schema(self):
        schema = GetCurrentWeatherTool().schema()
        assert schema["function"]["name"] == "get_current_weather"


class TestGetForecastTool:
    def test_no_api_key(self):
        with patch.dict(os.environ, {}, clear=True):
            os.environ.pop("OPENWEATHERMAP_API_KEY", None)
            result = GetForecastTool().execute(location="NYC")
        assert "error" in result
