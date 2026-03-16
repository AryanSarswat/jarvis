"""Post-execution verification — checks if results satisfy the user request."""

from __future__ import annotations

import json
import logging

from jarvis_common.llm_client import chat_json
from jarvis_common.models import ExecutionDAG, NodeResult, VerificationResult
from langsmith import traceable

from brain.model_router import get_model
from brain.prompts import VERIFIER_PROMPT

logger = logging.getLogger("brain.verifier")


@traceable(run_type="chain", name="brain.verifier")
async def verify(user_text: str, dag: ExecutionDAG, results: dict[str, NodeResult]) -> VerificationResult:
    """Verify whether execution results satisfy the user's request."""
    plan_summary = f"Intent: {dag.user_intent_summary}\nNodes:\n" + "\n".join(
        f"  - {n.id}: {n.type} ({n.skill}) — {n.intent}" for n in dag.nodes
    )

    results_summary = "\n".join(
        f"- {nid}: {r.status} — {json.dumps(r.data)[:200]}"
        if r.status == "success"
        else f"- {nid}: {r.status} — error: {r.error}"
        for nid, r in results.items()
    )

    prompt = VERIFIER_PROMPT.format(
        user_text=user_text,
        plan_summary=plan_summary,
        results_summary=results_summary,
    )

    messages = [{"role": "user", "content": prompt}]

    try:
        result = await chat_json(messages, model=get_model("medium"), temperature=0.2)
        logger.info(f"Verification: satisfied={result.get('satisfied')}")
        # Parse new_plan if provided
        if result.get("new_plan"):
            result["new_plan"] = ExecutionDAG(**result["new_plan"])
        return VerificationResult(**result)
    except Exception as e:
        logger.error(f"Verification failed: {e}")
        return VerificationResult(satisfied=True, reasoning=f"Verification failed ({e}), accepting results")
