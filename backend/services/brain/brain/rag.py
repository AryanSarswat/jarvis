"""RAG subagent — selects relevant tools/agents from catalog."""

from __future__ import annotations

import json
import logging

from jarvis_common.llm_client import chat_json
from jarvis_common.models import RAGSelection
from langsmith import traceable

from brain.model_router import get_model
from brain.prompts import RAG_SYSTEM_PROMPT
from brain.registry import get_catalog

logger = logging.getLogger("brain.rag")


@traceable(run_type="chain", name="brain.rag")
async def select_relevant(user_text: str) -> RAGSelection:
    """Select relevant tools and agents for the user query."""
    catalog = get_catalog()

    agent_catalog = "\n".join(
        f"- {name}: tools={[t['name'] for t in info['tools']]}, implemented={info['implemented']}"
        for name, info in catalog["agents"].items()
    )
    tool_catalog = "\n".join(f"- {name}: {info['description']}" for name, info in catalog["tools"].items())

    prompt = RAG_SYSTEM_PROMPT.format(agent_catalog=agent_catalog, tool_catalog=tool_catalog)

    messages = [
        {"role": "system", "content": prompt},
        {"role": "user", "content": user_text},
    ]

    try:
        result = await chat_json(messages, model=get_model("small"), temperature=0.3)
        logger.info(f"RAG selection: {json.dumps(result)[:200]}")
        return RAGSelection(**result)
    except Exception as e:
        logger.error(f"RAG selection failed: {e}")
        return RAGSelection(reasoning=f"RAG selection failed: {e}")
