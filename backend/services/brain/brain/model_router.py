"""Model routing — maps pipeline stages to LLM model tiers."""

from __future__ import annotations

import os

from jarvis_common.config import get_config


def _get_models_config() -> dict:
    config = get_config()
    return config.get("services", {}).get("brain", {}).get("models", {})


def get_model(tier: str) -> str | None:
    """Get model name for a tier (large/medium/small).

    Returns None to use the default LLM_MODEL env var.
    Falls back: config.yaml -> env var -> None (default).
    """
    models = _get_models_config()
    model = models.get(tier)
    if model:
        return model
    # Fallback to tier-specific env var
    env_key = f"LLM_MODEL_{tier.upper()}"
    return os.getenv(env_key) or None
