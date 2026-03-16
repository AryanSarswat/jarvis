"""Response renderer — aggregates results with JARVIS personality."""

from __future__ import annotations

import json
import logging

from jarvis_common.llm_client import chat
from jarvis_common.models import NodeResult
from langsmith import traceable

from brain.model_router import get_model
from brain.prompts import RENDERER_PROMPT

logger = logging.getLogger("brain.renderer")


@traceable(run_type="chain", name="brain.renderer")
async def render_response(user_text: str, results: dict[str, NodeResult]) -> str:
    """Compose a natural language response from execution results."""
    results_str = "\n".join(
        f"- {r.skill}: {json.dumps(r.data)}" if r.status == "success" else f"- {r.skill}: ERROR — {r.error}"
        for r in results.values()
    )

    prompt = RENDERER_PROMPT.format(user_text=user_text, results=results_str)
    messages = [{"role": "user", "content": prompt}]

    try:
        result = await chat(messages, model=get_model("small"), temperature=0.7)
        return result.get("content", "I've completed your request, but I'm having trouble putting it into words.")
    except Exception as e:
        logger.error(f"Renderer failed: {e}")
        parts = []
        for r in results.values():
            if r.status == "success":
                parts.append(f"{r.skill}: {json.dumps(r.data)}")
            elif r.status == "not_implemented":
                parts.append(f"I'm afraid {r.skill} isn't available yet.")
        return " ".join(parts) if parts else "I've processed your request."
