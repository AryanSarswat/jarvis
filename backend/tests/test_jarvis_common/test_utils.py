"""Tests for jarvis_common.utils."""

from jarvis_common.utils import gen_request_id, setup_logging


class TestGenRequestId:
    def test_length(self):
        rid = gen_request_id()
        assert len(rid) == 12

    def test_hex_chars(self):
        rid = gen_request_id()
        assert all(c in "0123456789abcdef" for c in rid)

    def test_unique(self):
        ids = {gen_request_id() for _ in range(100)}
        assert len(ids) == 100


class TestSetupLogging:
    def test_returns_logger(self):
        logger = setup_logging("test_logger")
        assert logger.name == "test_logger"

    def test_log_level(self):
        import logging

        logger = setup_logging("test_debug", level="DEBUG")
        assert logger.level == logging.DEBUG

    def test_has_handler(self):
        logger = setup_logging("test_handler")
        assert len(logger.handlers) >= 1
