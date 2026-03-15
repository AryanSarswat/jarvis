"""Configuration loader for .env + config.yaml."""

from __future__ import annotations

import os
from pathlib import Path

import yaml
from dotenv import load_dotenv

load_dotenv()

_config: dict | None = None


def get_config() -> dict:
    global _config
    if _config is None:
        config_path = os.getenv("CONFIG_PATH", "/app/config.yaml")
        alt_path = Path(__file__).parent.parent.parent / "config.yaml"
        p = Path(config_path)
        if not p.exists():
            p = alt_path
        if p.exists():
            with open(p) as f:
                _config = yaml.safe_load(f)
        else:
            _config = {}
    return _config


def get_service_url(service: str) -> str:
    """Get base URL for a service, respecting DOCKER_ENV."""
    cfg = get_config()
    port = cfg.get("services", {}).get(service, {}).get("port", 8000)
    if os.getenv("DOCKER_ENV"):
        return f"http://{service}:{port}"
    return f"http://localhost:{port}"


if __name__ == "__main__":
    import json

    config = get_config()
    print("Config:", json.dumps(config, indent=2)[:500])
    for svc in ("gateway", "auth", "perception", "brain", "agents", "output_composer"):
        print(f"  {svc}: {get_service_url(svc)}")
