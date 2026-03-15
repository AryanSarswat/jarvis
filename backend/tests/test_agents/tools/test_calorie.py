"""Tests for agents.tools.calorie."""

import os
from unittest.mock import patch

import agents.tools.calorie as cal_mod
from agents.tools.calorie import GetDailySummaryTool, LogFoodTool, SearchFoodTool


class TestCalorieTools:
    def setup_method(self):
        cal_mod._daily_log.clear()

    def test_log_food_no_api(self):
        with patch.dict(os.environ, {}, clear=True):
            os.environ.pop("NUTRITIONIX_APP_ID", None)
            os.environ.pop("NUTRITIONIX_API_KEY", None)
            result = LogFoodTool().execute(description="2 eggs")
        assert "logged" in result
        assert result["logged"]["description"] == "2 eggs"
        assert "note" in result

    def test_daily_summary(self):
        with patch.dict(os.environ, {}, clear=True):
            os.environ.pop("NUTRITIONIX_APP_ID", None)
            os.environ.pop("NUTRITIONIX_API_KEY", None)
            LogFoodTool().execute(description="toast")
            result = GetDailySummaryTool().execute()
        assert "entries" in result
        assert len(result["entries"]) == 1

    def test_search_food_no_api(self):
        with patch.dict(os.environ, {}, clear=True):
            os.environ.pop("NUTRITIONIX_APP_ID", None)
            os.environ.pop("NUTRITIONIX_API_KEY", None)
            result = SearchFoodTool().execute(query="apple")
        assert "error" in result
