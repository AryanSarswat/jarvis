"""Tests for brain.main."""

from unittest.mock import AsyncMock, patch

from brain.main import app
from httpx import ASGITransport, AsyncClient
from jarvis_common.models import TaskPlan


class TestBrainEndpoints:
    async def test_health(self):
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
            resp = await client.get("/health")
        assert resp.status_code == 200
        assert resp.json()["status"] == "ok"

    @patch("brain.main.orchestrate", new_callable=AsyncMock, return_value=("Hello!", []))
    @patch("brain.main.plan", new_callable=AsyncMock)
    async def test_think(self, mock_plan, mock_orch):
        mock_plan.return_value = (
            TaskPlan(user_intent_summary="greeting", raw_response="Hello!"),
            {"intent": "greeting", "task_count": 0, "has_raw_response": True, "duration_ms": 10},
        )
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
            resp = await client.post(
                "/think",
                json={
                    "request_id": "r1",
                    "user_text": "hello",
                    "auth_level": "owner",
                },
            )
        assert resp.status_code == 200
        assert resp.json()["response_text"] == "Hello!"
