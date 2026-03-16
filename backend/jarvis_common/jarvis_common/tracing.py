"""Shared LangSmith tracing utilities for cross-service trace propagation."""

from __future__ import annotations

import os

_TRACING_ENABLED = os.getenv("LANGCHAIN_TRACING_V2", "false").lower() == "true"
_LANGSMITH_HEADER_PREFIX = "langsmith-"


def get_trace_headers() -> dict:
    """Return current LangSmith span headers for outgoing HTTP calls."""
    if not _TRACING_ENABLED:
        return {}
    try:
        from langsmith.run_helpers import get_current_run_tree

        rt = get_current_run_tree()
        if rt is not None:
            return rt.to_headers()
    except Exception:
        pass
    return {}


def extract_langsmith_headers(headers: dict) -> dict:
    """Extract LangSmith propagation headers from an incoming request headers dict."""
    return {k: v for k, v in headers.items() if k.lower().startswith(_LANGSMITH_HEADER_PREFIX)}
