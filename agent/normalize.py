"""Validation, PII stripping, ID generation, and deduplication for listings."""

from __future__ import annotations

import hashlib
import re
from datetime import datetime, timezone

from agent.geo import in_pune, resolve_area
from agent.schemas import Listing, ListingDraft

MIN_CONFIDENCE = 0.5

_EMAIL_RE = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")
_PHONE_RE = re.compile(r"(?:\+91[\s\-]?|0)?[6-9]\d{4}[\s\-]?\d{5}\b")


def _normalize_key_part(value: str) -> str:
    return re.sub(r"\s+", " ", value.strip().casefold())


def make_listing_id(title: str, area_key: str) -> str:
    """Deterministic 12-char SHA-1 ID from normalized title + area."""
    raw = f"{_normalize_key_part(title)}|{_normalize_key_part(area_key)}"
    return hashlib.sha1(raw.encode("utf-8")).hexdigest()[:12]


def strip_personal_contacts(text: str) -> str:
    """Remove email addresses and Indian mobile phone numbers from descriptions."""
    cleaned = _EMAIL_RE.sub("", text)
    cleaned = _PHONE_RE.sub("", cleaned)
    cleaned = re.sub(r"\s{2,}", " ", cleaned).strip()
    return cleaned


def _is_http_url(url: str | None) -> bool:
    if not url:
        return False
    u = url.strip()
    return u.startswith("http://") or u.startswith("https://")


def finalize_with_reason(
    draft: ListingDraft,
    source_url: str,
) -> tuple[Listing | None, str | None]:
    """Validate and finalize a ListingDraft, returning (Listing, None) or (None, drop_reason)."""
    if draft.confidence < MIN_CONFIDENCE:
        return None, f"low_confidence ({draft.confidence:.2f} < {MIN_CONFIDENCE})"

    if not _is_http_url(draft.registration_url):
        return None, "missing_or_invalid_registration_url"

    if not _is_http_url(source_url):
        return None, "invalid_source_url"

    area = resolve_area(draft.area)
    if area is None:
        return None, f"unresolved_area ({draft.area})"

    if not in_pune(area.lat, area.lng):
        return None, f"outside_pune ({area.lat}, {area.lng})"

    description = strip_personal_contacts(draft.description)
    if not description:
        return None, "empty_description_after_pii_strip"

    listing = Listing(
        id=make_listing_id(draft.title, area.key),
        title=draft.title.strip(),
        title_mr=draft.title_mr.strip() if draft.title_mr else None,
        category=draft.category,
        description=description,
        area=area.key,
        venue=draft.venue.strip() if draft.venue else None,
        lat=area.lat,
        lng=area.lng,
        schedule=draft.schedule.strip() if draft.schedule else None,
        cost=draft.cost,
        accessibility_tags=list(dict.fromkeys(draft.accessibility_tags)),
        registration_url=draft.registration_url.strip(),  # type: ignore[union-attr]
        source_url=source_url.strip(),
        last_verified_at=datetime.now(timezone.utc),
        confidence=draft.confidence,
    )
    return listing, None


def finalize(draft: ListingDraft, source_url: str) -> Listing | None:
    """Validate and finalize a ListingDraft into a map-ready Listing, or None if dropped."""
    listing, _ = finalize_with_reason(draft, source_url)
    return listing


def dedupe(listings: list[Listing]) -> list[Listing]:
    """Deduplicate listings on normalized (title, area), keeping the highest confidence."""
    best_by_key: dict[tuple[str, str], Listing] = {}
    for item in listings:
        key = (_normalize_key_part(item.title), _normalize_key_part(item.area))
        existing = best_by_key.get(key)
        if existing is None or item.confidence > existing.confidence:
            best_by_key[key] = item
    return list(best_by_key.values())
