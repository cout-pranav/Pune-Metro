"""Configuration for the Sahabhag AI offline data agent."""

from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv

REPO_ROOT = Path(__file__).resolve().parent.parent
load_dotenv(REPO_ROOT / ".env")

EXTRACT_MODEL: str = os.getenv("AGENT_EXTRACT_MODEL", "gemini-3.5-flash-lite")
EXTRACT_THINKING: str = os.getenv("AGENT_EXTRACT_THINKING", "minimal")
ESCALATION_MODEL: str = os.getenv("AGENT_ESCALATION_MODEL", "gemini-4-argon")

_raw_data_dir = os.getenv("DATA_DIR", str(REPO_ROOT / "data"))
DATA_DIR: Path = (
    Path(_raw_data_dir)
    if Path(_raw_data_dir).is_absolute()
    else (REPO_ROOT / _raw_data_dir).resolve()
)

USER_AGENT: str = "SahabhagAI-bot/0.1"

# (south, west, north, east) covering Pune Municipal Corporation (PMC) + PCMC
PUNE_BBOX: tuple[float, float, float, float] = (18.40, 73.70, 18.75, 74.05)
