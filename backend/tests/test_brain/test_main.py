"""Tests for brain.main."""

from unittest.mock import AsyncMock, patch

from brain.main import app
from httpx import ASGITransport, AsyncClient
from jarvis_common.models import ExecutionDAG, RAGSelection


class TestBrainEndpoints:
    async def test_health(self):
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
            resp = await client.get("/health")
        assert resp.status_code == 200
        assert resp.json()["status"] == "ok"

    @patch("brain.main.render_response", new_callable=AsyncMock, return_value="Hello!")
    @patch("brain.main.verify", new_callable=AsyncMock)
    @patch("brain.main.execute_dag", new_callable=AsyncMock, return_value={})
    @patch("brain.main.plan", new_callable=AsyncMock)
    @patch("brain.main.select_relevant", new_callable=AsyncMock)
    async def test_think_chitchat(self, mock_rag, mock_plan, mock_exec, mock_verify, mock_render):
        mock_rag.return_value = RAGSelection(reasoning="chitchat")
        mock_plan.return_value = ExecutionDAG(user_intent_summary="greeting", raw_response="Hello!")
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
        # Chitchat bypass — no execution or rendering
        mock_exec.assert_not_called()
        mock_render.assert_not_called()
