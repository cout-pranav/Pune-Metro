"""Application configuration loaded from environment variables / .env."""

from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict

# Repo root is two levels above backend/app/config.py
_REPO_ROOT = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # Paths & CORS
    data_dir: str = str(_REPO_ROOT / "data")
    allowed_origins: str = "http://localhost:5173"

    # Query agent (Phase 1)
    query_model: str = "gemini-3.5-flash-lite"
    query_thinking: str = "low"
    search_mode: str = "agent"

    # Speech-to-Text (Phase 3)
    stt_provider: str = "gemma"
    stt_gemma_endpoint: str = ""
    stt_gemini_model: str = "gemini-3.8-flash"

    @property
    def data_path(self) -> Path:
        p = Path(self.data_dir)
        if not p.is_absolute():
            p = (_REPO_ROOT / p).resolve()
        return p

    @property
    def allowed_origins_list(self) -> list[str]:
        return [o.strip() for o in self.allowed_origins.split(",") if o.strip()]


settings = Settings()
