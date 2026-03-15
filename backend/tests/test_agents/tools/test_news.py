"""Tests for agents.tools.news."""

import os
from unittest.mock import patch

from agents.tools.news import GetHeadlinesTool, SearchNewsTool


class TestGetHeadlinesTool:
    def test_no_api_key(self):
        with patch.dict(os.environ, {}, clear=True):
            os.environ.pop("NEWSAPI_KEY", None)
            result = GetHeadlinesTool().execute()
        assert "error" in result


class TestSearchNewsTool:
    def test_no_api_key(self):
        with patch.dict(os.environ, {}, clear=True):
            os.environ.pop("NEWSAPI_KEY", None)
            result = SearchNewsTool().execute(query="AI")
        assert "error" in result
