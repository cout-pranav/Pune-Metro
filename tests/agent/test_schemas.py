"""Unit tests for agent.schemas."""

from __future__ import annotations

from datetime import datetime, timezone

import pytest
from pydantic import ValidationError

from agent.schemas import ExtractionResult, Listing, ListingDraft


def _valid_draft_payload() -> dict:
    return {
        "title": "Kothrud Sunday Runners",
        "title_mr": "कोथरूड रविवार धावपटू",
        "category": "running",
        "description": "Weekly 5K community run starting from Karve Statue.",
        "area": "Kothrud",
        "venue": "Karve Statue",
        "schedule": "Every Sunday 6:30 AM",
        "cost": "free",
        "accessibility_tags": ["beginner_friendly", "senior_friendly"],
        "registration_url": "https://forms.gle/example123",
        "source_url": "https://example.org/kothrud-runners",
        "confidence": 0.92,
    }


def test_listing_draft_valid():
    draft = ListingDraft(**_valid_draft_payload())
    assert draft.category == "running"
    assert draft.cost == "free"
    assert draft.confidence == pytest.approx(0.92)


def test_extraction_result_valid_and_empty():
    empty = ExtractionResult(listings=[])
    assert empty.listings == []

    res = ExtractionResult(listings=[_valid_draft_payload()])
    assert len(res.listings) == 1
    assert res.listings[0].title == "Kothrud Sunday Runners"


def test_listing_draft_invalid_category():
    payload = _valid_draft_payload()
    payload["category"] = "swimming"
    with pytest.raises(ValidationError):
        ListingDraft(**payload)


def test_listing_draft_invalid_cost():
    payload = _valid_draft_payload()
    payload["cost"] = "donation"
    with pytest.raises(ValidationError):
        ListingDraft(**payload)


def test_listing_draft_invalid_accessibility_tag():
    payload = _valid_draft_payload()
    payload["accessibility_tags"] = ["beginner_friendly", "pets_allowed"]
    with pytest.raises(ValidationError):
        ListingDraft(**payload)


def test_listing_draft_confidence_out_of_range():
    payload = _valid_draft_payload()
    payload["confidence"] = 1.5
    with pytest.raises(ValidationError):
        ListingDraft(**payload)

    payload["confidence"] = -0.1
    with pytest.raises(ValidationError):
        ListingDraft(**payload)


def test_listing_valid_and_invalid_urls():
    base = _valid_draft_payload()
    base.update(
        {
            "id": "abc123def456",
            "lat": 18.5074,
            "lng": 73.8077,
            "last_verified_at": datetime.now(timezone.utc),
        }
    )
    listing = Listing(**base)
    assert listing.id == "abc123def456"

    bad = dict(base, registration_url="javascript:alert(1)")
    with pytest.raises(ValidationError):
        Listing(**bad)
