"""Tests for perception.tts."""

from unittest.mock import MagicMock, patch

import pytest
from perception import tts


class TestSynthesize:
    def setup_method(self):
        tts._piper_ready = False

    def test_raises_when_not_ready(self):
        with pytest.raises(RuntimeError, match="not available"):
            tts.synthesize("hello")

    @patch("perception.tts.subprocess.run")
    def test_synthesize_success(self, mock_run):
        tts._piper_ready = True
        mock_proc = MagicMock()
        mock_proc.returncode = 0
        mock_run.return_value = mock_proc

        with patch("tempfile.NamedTemporaryFile") as mock_tmp:
            mock_file = MagicMock()
            mock_file.__enter__ = MagicMock(return_value=mock_file)
            mock_file.__exit__ = MagicMock(return_value=False)
            mock_file.name = "/tmp/test.wav"
            mock_file.read.return_value = b"RIFF wav data"
            mock_tmp.return_value = mock_file

            result = tts.synthesize("hello")
            assert result == b"RIFF wav data"


class TestLoadModel:
    def setup_method(self):
        tts._piper_ready = False

    @patch("perception.tts.subprocess.run")
    def test_load_success(self, mock_run):
        mock_run.return_value = MagicMock()
        tts.load_model()
        assert tts._piper_ready is True

    @patch("perception.tts.subprocess.run", side_effect=FileNotFoundError)
    def test_load_not_found(self, mock_run):
        tts.load_model()
        assert tts._piper_ready is False
