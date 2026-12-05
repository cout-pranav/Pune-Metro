"""Voice transcription endpoint."""

from fastapi import APIRouter, File, HTTPException, UploadFile
from pydantic import BaseModel

from ..stt import STTError, get_provider

router = APIRouter(prefix="/api/voice", tags=["voice"])

MAX_AUDIO_BYTES = 5 * 1024 * 1024  # 5 MB


class TranscribeResponse(BaseModel):
    transcript: str


@router.post("/transcribe", response_model=TranscribeResponse)
async def transcribe_voice(audio: UploadFile = File(...)) -> TranscribeResponse:
    """Transcribe an uploaded Marathi audio clip without storing it."""
    content_type = (audio.content_type or "").split(";")[0].strip().lower()
    if not content_type.startswith("audio/"):
        raise HTTPException(status_code=400, detail="voice.invalidMime")

    data = await audio.read(MAX_AUDIO_BYTES + 1)
    if not data:
        raise HTTPException(status_code=400, detail="voice.emptyAudio")
    if len(data) > MAX_AUDIO_BYTES:
        raise HTTPException(status_code=413, detail="voice.fileTooLarge")

    provider = get_provider()
    try:
        transcript = await provider.transcribe(data, content_type)
    except STTError as exc:
        raise HTTPException(status_code=502, detail="voice.transcribeError") from exc
    except Exception as exc:
        raise HTTPException(status_code=502, detail="voice.transcribeError") from exc

    return TranscribeResponse(transcript=transcript)
