"""Offline end-to-end pipeline test with mocked fetch and LLM extractor (A12)."""

from __future__ import annotations

import asyncio
import json
from pathlib import Path

from agent import run as agent_run
from agent.fetch import html_to_text
from agent.geo import in_pune
from agent.schemas import ExtractionResult, Listing, ListingDraft

FIXTURE_HTML = Path(__file__).parent / "fixtures" / "kothrud_running.html"


def test_offline_pipeline_end_to_end(tmp_path, monkeypatch):
    sources_path = tmp_path / "sources.json"
    out_path = tmp_path / "listings.json"
    sources_path.write_text(
        json.dumps([{"url": "https://example.org/kothrud-runners", "category_hint": "running"}]),
        encoding="utf-8",
    )

    def fake_fetch_page(url: str) -> str | None:
        return html_to_text(FIXTURE_HTML.read_text(encoding="utf-8"), base_url=url)

    async def fake_extract(url: str, text: str, *, agent=None) -> ExtractionResult:
        assert "https://forms.gle/kothrud-run-2026" in text
        return ExtractionResult(
            listings=[
                ListingDraft(
                    title="Kothrud Sunday Runners",
                    title_mr="कोथरूड रविवार धावपटू",
                    category="running",
                    description="Free weekly 5K community run starting from Karve Statue.",
                    area="Kothrud",
                    venue="Karve Statue",
                    schedule="Every Sunday 6:30 AM",
                    cost="free",
                    accessibility_tags=["beginner_friendly", "senior_friendly"],
                    registration_url="https://forms.gle/kothrud-run-2026",
                    source_url=url,
                    confidence=0.95,
                ),
                # Should be dropped: outside Pune
                ListingDraft(
                    title="Marine Drive Cyclists",
                    title_mr="मरीन ड्राईव्ह सायकलस्वार",
                    category="cycling",
                    description="Coastal ride in Mumbai.",
                    area="Mumbai",
                    cost="free",
                    registration_url="https://example.org/mumbai",
                    source_url=url,
                    confidence=0.9,
                ),
                # Should be dropped: missing registration_url
                ListingDraft(
                    title="No Link Walk",
                    title_mr="लिंक नसलेली सहल",
                    category="gardens_nature",
                    description="Walk with no signup URL.",
                    area="Baner",
                    cost="free",
                    registration_url=None,
                    source_url=url,
                    confidence=0.9,
                ),
            ]
        )

    monkeypatch.setattr(agent_run, "fetch_page", fake_fetch_page)
    monkeypatch.setattr(agent_run, "extract", fake_extract)
    monkeypatch.setattr(agent_run, "build_extractor_agent", lambda: object())

    listings = asyncio.run(agent_run.run_pipeline(sources_path, out_path, merge_manual=False))
    assert len(listings) == 1
    assert out_path.exists()

    written = json.loads(out_path.read_text(encoding="utf-8"))
    assert len(written) == 1
    parsed = Listing(**written[0])
    assert parsed.area == "kothrud"
    assert in_pune(parsed.lat, parsed.lng)
    assert parsed.registration_url.startswith("https://")
