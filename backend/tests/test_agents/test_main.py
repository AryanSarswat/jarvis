"""Tests for agents.main."""

from unittest.mock import AsyncMock, patch

from httpx import ASGITransport, AsyncClient
from jarvis_common.models import AgentResult

# Patch lifespan to skip registry initialization
with patch("agents.main.init_registry"):
    from agents.main import app


class TestAgentsEndpoints:
    async def test_health(self):
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
            resp = await client.get("/health")
        assert resp.status_code == 200
        assert resp.json()["status"] == "ok"

    @patch(
        "agents.main.list_agents",
        return_value=[{"name": "weather", "is_stub": False, "tools": ["get_current_weather"]}],
    )
    async def test_agents_list(self, mock_list):
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
            resp = await client.get("/agents")
        assert resp.status_code == 200
        assert len(resp.json()["agents"]) == 1

    @patch("agents.main.get_agent")
    async def test_execute_success(self, mock_get):
        mock_agent = AsyncMock()
        mock_agent.execute.return_value = AgentResult(
            task_id="t1",
            skill="weather",
            status="success",
            data={"temp": 72},
        )
        mock_get.return_value = mock_agent
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
            resp = await client.post(
                "/execute",
                json={
                    "task_id": "t1",
                    "skill": "weather",
                    "action": "get weather",
                },
            )
        assert resp.status_code == 200
        assert resp.json()["status"] == "success"

    @patch("agents.main.get_agent", return_value=None)
    async def test_execute_unknown_skill(self, mock_get):
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
            resp = await client.post(
                "/execute",
                json={
                    "task_id": "t1",
                    "skill": "nonexistent",
                    "action": "do something",
                },
            )
        assert resp.status_code == 200
        assert resp.json()["status"] == "error"
        assert "Unknown agent" in resp.json()["error"]
