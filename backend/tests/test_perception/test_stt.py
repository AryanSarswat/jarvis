"""Tests for perception.stt."""

from unittest.mock import MagicMock, patch

import pytest
from perception import stt


class TestTranscribe:
    def setup_method(self):
        stt._model = None

    def teardown_method(self):
        stt._model = None

    def test_raises_without_model(self):
        with pytest.raises(RuntimeError, match="not loaded"):
            stt.transcribe(b"audio data")

    def test_transcribe_with_model(self):
        mock_segment = MagicMock()
        mock_segment.text = " Hello world "
        mock_model = MagicMock()
        mock_model.transcribe.return_value = [mock_segment]
        stt._model = mock_model

        result = stt.transcribe(b"fake audio bytes")
        assert result["text"] == "Hello world"
        assert result["confidence"] == 0.95
        assert result["language"] == "en"


class TestLoadModel:
    def setup_method(self):
        stt._model = None

    def teardown_method(self):
        stt._model = None

    @patch("perception.stt.Model")
    def test_load_model(self, mock_model_cls):
        mock_model_cls.return_value = MagicMock()
        stt.load_model()
        assert stt._model is not None
        mock_model_cls.assert_called_once()
