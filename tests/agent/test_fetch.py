"""Unit tests for agent.fetch (A4)."""

from __future__ import annotations

from pathlib import Path

from agent.fetch import html_to_text

FIXTURE = Path(__file__).parent / "fixtures" / "kothrud_running.html"


def test_html_to_text_drops_noise_and_keeps_registration_link():
    html = FIXTURE.read_text(encoding="utf-8")
    text = html_to_text(html, base_url="https://example.org/clubs/kothrud")

    assert "Kothrud Sunday Runners" in text
    assert "Register here (https://forms.gle/kothrud-run-2026)" in text
    assert "ignore me" not in text
    assert "Copyright 2026" not in text
    assert "Home" not in text


def test_html_to_text_truncates_to_max_chars():
    long_html = f"<html><body><p>{'Pune ' * 10000}</p></body></html>"
    text = html_to_text(long_html, max_chars=20_000)
    assert len(text) <= 20_000
