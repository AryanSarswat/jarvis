"""Tests for brain.agent_executor."""

from unittest.mock import patch

import respx
from brain.agent_executor import execute_tasks
from httpx import Response


class TestExecuteTasks:
    async def test_empty_list(self):
        result = await execute_tasks([])
        assert result == []

    @respx.mock
    async def test_dispatch_success(self):
        with patch("brain.agent_executor.get_service_url", return_value="http://agents:8004"):
            respx.post("http://agents:8004/execute").mock(
                return_value=Response(
                    200,
                    json={
                        "task_id": "t1",
                        "skill": "weather",
                        "status": "success",
                        "data": {"temp": 72},
                    },
                )
            )
            results = await execute_tasks([{"id": "t1", "skill": "weather", "action": "get weather"}])
        assert len(results) == 1
        assert results[0].status == "success"

    @respx.mock
    async def test_http_failure(self):
        with patch("brain.agent_executor.get_service_url", return_value="http://agents:8004"):
            respx.post("http://agents:8004/execute").mock(return_value=Response(500))
            results = await execute_tasks([{"id": "t1", "skill": "weather", "action": "get weather"}])
        assert len(results) == 1
        assert results[0].status == "error"
