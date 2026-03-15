"""Shared utilities."""

from __future__ import annotations

import logging
import sys
import uuid


def gen_request_id() -> str:
    return uuid.uuid4().hex[:12]


def setup_logging(name: str, level: str = "INFO") -> logging.Logger:
    logger = logging.getLogger(name)
    if not logger.handlers:
        handler = logging.StreamHandler(sys.stdout)
        handler.setFormatter(
            logging.Formatter(
                "%(asctime)s | %(name)s | %(levelname)s | %(message)s",
                datefmt="%H:%M:%S",
            )
        )
        logger.addHandler(handler)
    logger.setLevel(getattr(logging, level.upper(), logging.INFO))
    return logger


if __name__ == "__main__":
    rid = gen_request_id()
    print(f"Request ID: {rid} (len={len(rid)})")
    logger = setup_logging("demo", level="DEBUG")
    logger.debug("Debug message")
    logger.info("Info message")
