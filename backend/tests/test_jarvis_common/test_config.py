"""Tests for jarvis_common.config."""

import os
from pathlib import Path
from unittest.mock import patch

import jarvis_common.config as config_mod


class TestGetConfig:
    def setup_method(self):
        config_mod._config = None

    def teardown_method(self):
        config_mod._config = None

    def test_loads_yaml(self, tmp_path):
        cfg_file = tmp_path / "config.yaml"
        cfg_file.write_text("services:\n  gateway:\n    port: 9000\n")
        with patch.dict(os.environ, {"CONFIG_PATH": str(cfg_file)}):
            result = config_mod.get_config()
        assert result["services"]["gateway"]["port"] == 9000

    def test_returns_empty_when_no_file(self):
        with patch.dict(os.environ, {"CONFIG_PATH": "/nonexistent/config.yaml"}):
            # Also patch alt_path to not exist
            with patch.object(Path, "exists", return_value=False):
                result = config_mod.get_config()
        assert result == {}

    def test_caches_config(self, tmp_path):
        cfg_file = tmp_path / "config.yaml"
        cfg_file.write_text("key: value\n")
        with patch.dict(os.environ, {"CONFIG_PATH": str(cfg_file)}):
            r1 = config_mod.get_config()
            r2 = config_mod.get_config()
        assert r1 is r2


class TestGetServiceUrl:
    def setup_method(self):
        config_mod._config = None

    def teardown_method(self):
        config_mod._config = None

    def test_localhost_no_docker(self):
        config_mod._config = {"services": {"auth": {"port": 8001}}}
        with patch.dict(os.environ, {}, clear=True):
            os.environ.pop("DOCKER_ENV", None)
            url = config_mod.get_service_url("auth")
        assert url == "http://localhost:8001"

    def test_docker_env(self):
        config_mod._config = {"services": {"auth": {"port": 8001}}}
        with patch.dict(os.environ, {"DOCKER_ENV": "1"}):
            url = config_mod.get_service_url("auth")
        assert url == "http://auth:8001"

    def test_default_port(self):
        config_mod._config = {}
        with patch.dict(os.environ, {}, clear=True):
            os.environ.pop("DOCKER_ENV", None)
            url = config_mod.get_service_url("unknown")
        assert url == "http://localhost:8000"
