"""Tests for the voice transcription endpoint and STT provider factory."""

from unittest.mock import AsyncMock, patch

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.routers.voice import MAX_AUDIO_BYTES
from app.stt.base import STTError, get_provider
from app.stt.gemini import GeminiSTTProvider
from app.stt.gemma import GemmaSTTProvider

client = TestClient(app)


def test_get_provider_factory(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr("app.stt.base.settings.stt_provider", "gemma")
    assert isinstance(get_provider(), GemmaSTTProvider)

    monkeypatch.setattr("app.stt.base.settings.stt_provider", "gemini")
    assert isinstance(get_provider(), GeminiSTTProvider)

    monkeypatch.setattr("app.stt.base.settings.stt_provider", "unknown")
    with pytest.raises(ValueError, match="Unsupported STT_PROVIDER"):
        get_provider()


def test_transcribe_success() -> None:
    mock_provider = AsyncMock()
    mock_provider.transcribe.return_value = "कोथरूडमध्ये धावण्याचा ग्रुप"

    with patch("app.routers.voice.get_provider", return_value=mock_provider):
        response = client.post(
            "/api/voice/transcribe",
            files={"audio": ("clip.webm", b"fake-audio-bytes", "audio/webm;codecs=opus")},
        )

    assert response.status_code == 200
    assert response.json() == {"transcript": "कोथरूडमध्ये धावण्याचा ग्रुप"}
    mock_provider.transcribe.assert_awaited_once_with(b"fake-audio-bytes", "audio/webm")


def test_transcribe_rejects_non_audio_mime() -> None:
    response = client.post(
        "/api/voice/transcribe",
        files={"audio": ("notes.txt", b"hello", "text/plain")},
    )
    assert response.status_code == 400
    assert response.json()["detail"] == "voice.invalidMime"


def test_transcribe_rejects_empty_audio() -> None:
    response = client.post(
        "/api/voice/transcribe",
        files={"audio": ("empty.webm", b"", "audio/webm")},
    )
    assert response.status_code == 400
    assert response.json()["detail"] == "voice.emptyAudio"


def test_transcribe_rejects_oversized_file() -> None:
    oversized = b"x" * (MAX_AUDIO_BYTES + 1)
    response = client.post(
        "/api/voice/transcribe",
        files={"audio": ("big.webm", oversized, "audio/webm")},
    )
    assert response.status_code == 413
    assert response.json()["detail"] == "voice.fileTooLarge"


def test_transcribe_provider_error_returns_502() -> None:
    mock_provider = AsyncMock()
    mock_provider.transcribe.side_effect = STTError("upstream down")

    with patch("app.routers.voice.get_provider", return_value=mock_provider):
        response = client.post(
            "/api/voice/transcribe",
            files={"audio": ("clip.webm", b"fake-audio-bytes", "audio/webm")},
        )

    assert response.status_code == 502
    assert response.json()["detail"] == "voice.transcribeError"
