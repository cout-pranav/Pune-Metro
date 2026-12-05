"""Pune + PCMC area resolver and geofence helpers."""

from __future__ import annotations

import json
import re
import unicodedata
from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, Field

from agent.config import DATA_DIR, PUNE_BBOX


class Area(BaseModel):
    """A Pune or PCMC neighbourhood entry from data/areas.json."""

    key: str
    name_en: str
    name_mr: str
    aliases: list[str] = Field(default_factory=list)
    lat: float
    lng: float
    jurisdiction: Literal["PMC", "PCMC"]


def _normalize_text(value: str) -> str:
    text = unicodedata.normalize("NFC", value).casefold().strip()
    text = re.sub(r"[\s_\-,./()]+", " ", text).strip()
    return text


@lru_cache(maxsize=4)
def load_areas(areas_path: Path | None = None) -> tuple[Area, ...]:
    """Load and cache the Pune/PCMC area table."""
    path = areas_path or (DATA_DIR / "areas.json")
    raw = json.loads(path.read_text(encoding="utf-8"))
    return tuple(Area(**item) for item in raw)


def resolve_area(text: str | None, *, areas_path: Path | None = None) -> Area | None:
    """Resolve an English, Marathi, or alias area name to an Area, or None."""
    if not text:
        return None
    needle = _normalize_text(text)
    if not needle:
        return None

    areas = load_areas(areas_path)

    # Exact match pass on key, name_en, name_mr, aliases
    for area in areas:
        candidates = (area.key, area.name_en, area.name_mr, *area.aliases)
        if any(_normalize_text(c) == needle for c in candidates):
            return area

    # Substring fallback for strings like "Kothrud, Pune" or "कोथरूड, पुणे"
    for area in areas:
        candidates = (area.name_en, area.name_mr, *area.aliases)
        for candidate in candidates:
            norm = _normalize_text(candidate)
            if norm and len(norm) >= 3 and norm in needle:
                return area

    return None


def in_pune(lat: float, lng: float) -> bool:
    """Return True if (lat, lng) falls inside PUNE_BBOX (south, west, north, east)."""
    south, west, north, east = PUNE_BBOX
    return south <= lat <= north and west <= lng <= east
