"""Tests for agents.tools.web_search."""

import os
from unittest.mock import patch

from agents.tools.web_search import ScrapeUrlTool, SearchWebTool


class TestSearchWebTool:
    def test_no_api_key(self):
        with patch.dict(os.environ, {}, clear=True):
            os.environ.pop("TAVILY_API_KEY", None)
            result = SearchWebTool().execute(query="test")
        assert "error" in result
        assert result["query"] == "test"


class TestScrapeUrlTool:
    def test_invalid_url(self):
        result = ScrapeUrlTool().execute(url="http://localhost:99999/nope")
        assert "error" in result
