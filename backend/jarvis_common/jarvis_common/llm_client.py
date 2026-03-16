"""Async LLM client wrapping OpenAI SDK for LMStudio compatibility."""

from __future__ import annotations

import json
import os

from langsmith import traceable
from openai import AsyncOpenAI

_client: AsyncOpenAI | None = None


def get_client() -> AsyncOpenAI:
    global _client
    if _client is None:
        _client = AsyncOpenAI(
            base_url=os.getenv("LLM_BASE_URL", "http://host.docker.internal:1234/v1"),
            api_key=os.getenv("LLM_API_KEY", "lm-studio"),
        )
    return _client


@traceable(run_type="llm", name="llm.chat")
async def chat(
    messages: list[dict],
    model: str | None = None,
    temperature: float = 0.7,
    tools: list[dict] | None = None,
    tool_choice: str | None = None,
) -> dict:
    """Send a chat completion request and return the response message dict."""
    client = get_client()
    model = model or os.getenv("LLM_MODEL", "default")
    kwargs: dict = dict(
        model=model,
        messages=messages,
        temperature=temperature,
    )
    if tools:
        kwargs["tools"] = tools
    if tool_choice:
        kwargs["tool_choice"] = tool_choice

    resp = await client.chat.completions.create(**kwargs)
    msg = resp.choices[0].message
    result = {"role": "assistant", "content": msg.content}
    if msg.tool_calls:
        result["tool_calls"] = [
            {
                "id": tc.id,
                "type": "function",
                "function": {
                    "name": tc.function.name,
                    "arguments": tc.function.arguments,
                },
            }
            for tc in msg.tool_calls
        ]
    return result


@traceable(run_type="llm", name="llm.chat_json")
async def chat_json(
    messages: list[dict],
    model: str | None = None,
    temperature: float = 0.3,
) -> dict:
    """Chat expecting a JSON response. Parses and returns the dict."""
    client = get_client()
    model = model or os.getenv("LLM_MODEL", "default")
    resp = await client.chat.completions.create(
        model=model,
        messages=messages,
        temperature=temperature,
        response_format={"type": "json_object"},
    )
    content = resp.choices[0].message.content or "{}"
    return json.loads(content)


if __name__ == "__main__":
    import asyncio

    async def demo():
        client = get_client()
        print(f"Client base_url: {client.base_url}")
        result = await chat([{"role": "user", "content": "Say hello in one sentence."}])
        print(f"Chat response: {result}")

    asyncio.run(demo())
