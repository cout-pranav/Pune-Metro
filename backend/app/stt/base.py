"""Base interface and factory for Speech-to-Text providers."""

from abc import ABC, abstractmethod

from ..config import settings

MARATHI_STT_PROMPT = (
    "Transcribe the following speech segment in Marathi into Marathi text. "
    "Only output the transcription, with no newlines."
)


class STTError(Exception):
    """Raised when an STT provider fails to transcribe audio."""


class STTProvider(ABC):
    """Abstract base class for Speech-to-Text providers."""

    @abstractmethod
    async def transcribe(self, audio: bytes, mime: str, language: str = "mr") -> str:
        """Transcribe raw audio bytes into text."""


def get_provider() -> STTProvider:
    """Return the configured STT provider based on STT_PROVIDER."""
    provider_name = settings.stt_provider.strip().lower()
    if provider_name == "gemini":
        from .gemini import GeminiSTTProvider

        return GeminiSTTProvider()
    if provider_name == "gemma":
        from .gemma import GemmaSTTProvider

        return GemmaSTTProvider()
    raise ValueError(f"Unsupported STT_PROVIDER: {settings.stt_provider}")
