"""Gemini Speech-to-Text fallback adapter using google-genai."""

import asyncio

from google import genai
from google.genai import types

from ..config import settings
from .base import MARATHI_STT_PROMPT, STTError, STTProvider


class GeminiSTTProvider(STTProvider):
    """Fallback STT provider using Gemini via google-genai."""

    def __init__(self, model: str | None = None) -> None:
        self.model = (model if model is not None else settings.stt_gemini_model).strip()

    async def transcribe(self, audio: bytes, mime: str, language: str = "mr") -> str:
        if not self.model:
            raise STTError("STT_GEMINI_MODEL is not configured")

        def _call() -> str:
            client = genai.Client()
            response = client.models.generate_content(
                model=self.model,
                contents=[
                    types.Part.from_bytes(data=audio, mime_type=mime),
                    MARATHI_STT_PROMPT,
                ],
            )
            return (response.text or "").strip()

        try:
            text = await asyncio.to_thread(_call)
        except Exception as exc:
            raise STTError(f"Gemini STT request failed: {exc}") from exc

        if not text:
            raise STTError("Gemini STT returned an empty transcript")
        return text.replace("\n", " ").strip()
