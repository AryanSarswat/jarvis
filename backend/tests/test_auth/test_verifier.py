"""Tests for auth.verifier."""

from auth.verifier import verify
from jarvis_common.models import CommonRequestEnvelope


class TestVerify:
    async def test_returns_owner(self):
        env = CommonRequestEnvelope()
        result = await verify(env)
        assert result.authenticated is True
        assert result.auth_level == "owner"
        assert result.user_id == "aryan"
        assert result.session_token == "stub-token"
