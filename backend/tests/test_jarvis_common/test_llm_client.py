"""Tests for jarvis_common.llm_client."""

from unittest.mock import AsyncMock, MagicMock

import jarvis_common.llm_client as llm_mod
import pytest


class TestGetClient:
    def setup_method(self):
        llm_mod._client = None

    def teardown_method(self):
        llm_mod._client = None

    def test_returns_client(self):
        client = llm_mod.get_client()
        assert client is not None

    def test_singleton(self):
        c1 = llm_mod.get_client()
        c2 = llm_mod.get_client()
        assert c1 is c2


class TestChat:
    @pytest.fixture(autouse=True)
    def reset_client(self):
        llm_mod._client = None
        yield
        llm_mod._client = None

    async def test_chat_returns_content(self):
        mock_msg = MagicMock()
        mock_msg.content = "Hello!"
        mock_msg.tool_calls = None
        mock_choice = MagicMock()
        mock_choice.message = mock_msg
        mock_resp = MagicMock()
        mock_resp.choices = [mock_choice]

        mock_client = MagicMock()
        mock_client.chat.completions.create = AsyncMock(return_value=mock_resp)
        llm_mod._client = mock_client

        result = await llm_mod.chat([{"role": "user", "content": "hi"}])
        assert result["role"] == "assistant"
        assert result["content"] == "Hello!"
        assert "tool_calls" not in result

    async def test_chat_with_tool_calls(self):
        mock_tc = MagicMock()
        mock_tc.id = "tc1"
        mock_tc.function.name = "get_weather"
        mock_tc.function.arguments = '{"location": "NYC"}'

        mock_msg = MagicMock()
        mock_msg.content = None
        mock_msg.tool_calls = [mock_tc]
        mock_choice = MagicMock()
        mock_choice.message = mock_msg
        mock_resp = MagicMock()
        mock_resp.choices = [mock_choice]

        mock_client = MagicMock()
        mock_client.chat.completions.create = AsyncMock(return_value=mock_resp)
        llm_mod._client = mock_client

        result = await llm_mod.chat(
            [{"role": "user", "content": "weather?"}],
            tools=[{"type": "function", "function": {"name": "get_weather"}}],
        )
        assert "tool_calls" in result
        assert result["tool_calls"][0]["function"]["name"] == "get_weather"


class TestChatJson:
    @pytest.fixture(autouse=True)
    def reset_client(self):
        llm_mod._client = None
        yield
        llm_mod._client = None

    async def test_parses_json(self):
        mock_msg = MagicMock()
        mock_msg.content = '{"key": "value"}'
        mock_choice = MagicMock()
        mock_choice.message = mock_msg
        mock_resp = MagicMock()
        mock_resp.choices = [mock_choice]

        mock_client = MagicMock()
        mock_client.chat.completions.create = AsyncMock(return_value=mock_resp)
        llm_mod._client = mock_client

        result = await llm_mod.chat_json([{"role": "user", "content": "json please"}])
        assert result == {"key": "value"}

    async def test_empty_content_returns_empty_dict(self):
        mock_msg = MagicMock()
        mock_msg.content = None
        mock_choice = MagicMock()
        mock_choice.message = mock_msg
        mock_resp = MagicMock()
        mock_resp.choices = [mock_choice]

        mock_client = MagicMock()
        mock_client.chat.completions.create = AsyncMock(return_value=mock_resp)
        llm_mod._client = mock_client

        result = await llm_mod.chat_json([{"role": "user", "content": "json"}])
        assert result == {}
