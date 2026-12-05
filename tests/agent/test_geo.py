"""Unit tests for agent.geo (A7)."""

from __future__ import annotations

from agent.geo import in_pune, load_areas, resolve_area


def test_all_areas_inside_pune_bbox():
    areas = load_areas()
    assert len(areas) >= 25
    for area in areas:
        assert in_pune(area.lat, area.lng), f"{area.key} outside PUNE_BBOX"


def test_resolve_area_english_marathi_and_aliases():
    kothrud_en = resolve_area("Kothrud")
    assert kothrud_en is not None
    assert kothrud_en.key == "kothrud"

    kothrud_mr = resolve_area("कोथरूड")
    assert kothrud_mr is not None
    assert kothrud_mr.key == "kothrud"

    alias = resolve_area("Karve Statue, Kothrud")
    assert alias is not None
    assert alias.key == "kothrud"

    pcmc = resolve_area("पिंपरी")
    assert pcmc is not None
    assert pcmc.jurisdiction == "PCMC"


def test_resolve_area_outside_pune_returns_none():
    assert resolve_area("Mumbai") is None
    assert resolve_area("मुंबई") is None
    assert resolve_area("") is None
    assert resolve_area(None) is None


def test_in_pune_bbox():
    assert in_pune(18.5204, 73.8567) is True  # Pune center
    assert in_pune(19.0760, 72.8777) is False  # Mumbai
