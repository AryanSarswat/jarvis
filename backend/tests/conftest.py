"""Shared test fixtures."""

import sys
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

# Stub out native packages unavailable in CI (pywhispercpp requires compiled whisper.cpp)
for _pkg in ["pywhispercpp", "pywhispercpp.model"]:
    sys.modules.setdefault(_pkg, MagicMock())

# Ensure all service packages are importable
_backend = Path(__file__).resolve().parent.parent
for p in [
    _backend / "jarvis_common",
    _backend / "services" / "gateway",
    _backend / "services" / "auth",
    _backend / "services" / "perception",
    _backend / "services" / "brain",
    _backend / "services" / "agents",
    _backend / "services" / "output_composer",
]:
    sp = str(p)
    if sp not in sys.path:
        sys.path.insert(0, sp)

# Clear namespace-package version so the real package is found
for mod_name in list(sys.modules):
    if mod_name == "jarvis_common" or mod_name.startswith("jarvis_common."):
        if getattr(sys.modules[mod_name], "__file__", None) is None:
            del sys.modules[mod_name]

from jarvis_common.models import (  # noqa: E402
    AgentTask,
    AuthResult,
    BrainInput,
    CommonRequestEnvelope,
    Payload,
    Source,
    TaskItem,
    TaskPlan,
)


@pytest.fixture
def sample_envelope():
    return CommonRequestEnvelope(
        request_id="test123",
        source=Source(node_id="repl", type="repl"),
        payload=Payload(text="Hello JARVIS"),
    )


@pytest.fixture
def sample_auth_result():
    return AuthResult(authenticated=True, auth_level="owner", user_id="aryan", session_token="stub-token")


@pytest.fixture
def sample_brain_input():
    return BrainInput(request_id="test123", user_text="Hello JARVIS", auth_level="owner", user_id="aryan")


@pytest.fixture
def sample_agent_task():
    return AgentTask(task_id="t1", skill="weather", action="Get weather in NYC")


@pytest.fixture
def sample_task_plan():
    return TaskPlan(
        user_intent_summary="Check weather",
        tasks=[
            TaskItem(id="t1", skill="weather", action="Get weather in NYC"),
            TaskItem(id="t2", skill="news", action="Get news", depends_on=["t1"]),
        ],
    )


@pytest.fixture
def tmp_json_file(tmp_path):
    return tmp_path / "test_data.json"


@pytest.fixture
def mock_config():
    test_config = {
        "services": {
            "gateway": {"port": 8000},
            "auth": {"port": 8001},
            "perception": {"port": 8002},
            "brain": {"port": 8003},
            "agents": {"port": 8004},
            "output_composer": {"port": 8005},
        },
        "personality": {
            "tts_params": {
                "jarvis": {"voice": "en_US-lessac-medium", "speed": 1.0, "pitch": 1.0},
            },
        },
        "agents": {
            "common_tools": ["get_current_time", "get_user_profile"],
            "registry": {},
        },
    }
    with patch("jarvis_common.config._config", test_config):
        yield test_config


@pytest.fixture
def mock_service_urls():
    with patch(
        "jarvis_common.config.get_service_url",
        side_effect=lambda s: (
            f"http://localhost:{
                8000 + ['gateway', 'auth', 'perception', 'brain', 'agents', 'output_composer'].index(s)
            }"
        ),
    ):
        yield
