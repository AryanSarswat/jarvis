"""Auth verifier — stub: always returns owner."""

from jarvis_common.models import AuthResult


async def verify(envelope) -> AuthResult:
    """Stub verifier: everyone is the owner."""
    return AuthResult(
        authenticated=True,
        auth_level="owner",
        user_id="aryan",
        session_token="stub-token",
    )


if __name__ == "__main__":
    import asyncio

    from jarvis_common.models import CommonRequestEnvelope

    async def demo():
        env = CommonRequestEnvelope()
        result = await verify(env)
        print(f"Auth result: {result}")

    asyncio.run(demo())
