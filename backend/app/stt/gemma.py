"""Gemma 4 E4B Speech-to-Text adapter."""

import base64

import httpx

from ..config import settings
from .base import MARATHI_STT_PROMPT, STTError, STTProvider


class GemmaSTTProvider(STTProvider):
    """Calls a Gemma 4 E4B HTTP endpoint for Marathi speech transcription."""

    def __init__(self, endpoint: str | None = None, timeout: float = 30.0) -> None:
        self.endpoint = (endpoint if endpoint is not None else settings.stt_gemma_endpoint).strip()
        self.timeout = timeout

    async def transcribe(self, audio: bytes, mime: str, language: str = "mr") -> str:
        if not self.endpoint:
            raise STTError("STT_GEMMA_ENDPOINT is not configured")

        payload = {
            "prompt": MARATHI_STT_PROMPT,
            "language": language,
            "audio_base64": base64.b64encode(audio).decode("ascii"),
            "mime_type": mime,
        }

        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.post(self.endpoint, json=payload)
                response.raise_for_status()
                data = response.json()
        except httpx.HTTPError as exc:
            raise STTError(f"Gemma STT request failed: {exc}") from exc
        except ValueError as exc:
            raise STTError(f"Invalid JSON from Gemma STT endpoint: {exc}") from exc

        text = (data.get("text") or data.get("transcript") or "").strip()
        if not text:
            raise STTError("Gemma STT returned an empty transcript")
        return text.replace("\n", " ").strip()
