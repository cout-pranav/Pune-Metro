"""Unit tests for agent.normalize (A8-A9)."""

from __future__ import annotations

from agent.normalize import dedupe, finalize
from agent.schemas import ListingDraft


def _draft(**overrides) -> ListingDraft:
    base = {
        "title": "Kothrud Sunday Runners",
        "title_mr": "कोथरूड रविवार धावपटू",
        "category": "running",
        "description": "Free 5K community run. Contact rahul@example.com or +91 9876543210.",
        "area": "Kothrud",
        "venue": "Karve Statue",
        "schedule": "Every Sunday 6:30 AM",
        "cost": "free",
        "accessibility_tags": ["beginner_friendly"],
        "registration_url": "https://forms.gle/kothrud5k",
        "source_url": "https://example.org/kothrud-runners",
        "confidence": 0.9,
    }
    base.update(overrides)
    return ListingDraft(**base)


def test_finalize_valid_strips_pii_and_sets_coords():
    listing = finalize(_draft(), "https://example.org/kothrud-runners")
    assert listing is not None
    assert listing.area == "kothrud"
    assert len(listing.id) == 12
    assert "rahul@example.com" not in listing.description
    assert "9876543210" not in listing.description
    assert 18.40 <= listing.lat <= 18.75
    assert 73.70 <= listing.lng <= 74.05


def test_finalize_drops_unresolved_area():
    assert finalize(_draft(area="Mumbai"), "https://example.org/m") is None


def test_finalize_drops_missing_or_non_http_registration_url():
    assert finalize(_draft(registration_url=None), "https://example.org/k") is None
    assert finalize(_draft(registration_url="mailto:club@example.org"), "https://example.org/k") is None


def test_finalize_drops_low_confidence():
    assert finalize(_draft(confidence=0.49), "https://example.org/k") is None


def test_dedupe_keeps_higher_confidence():
    low = finalize(_draft(title="Kothrud   Sunday Runners", confidence=0.6), "https://example.org/a")
    high = finalize(_draft(title="kothrud sunday runners", confidence=0.95), "https://example.org/b")
    assert low is not None and high is not None

    merged = dedupe([low, high])
    assert len(merged) == 1
    assert merged[0].confidence == 0.95
