"""Live-model evals X1-X5 for listing_extractor (Sankalak).

Run explicitly with:
    pytest tests/agent/evals/listing_extractor -m eval -q
"""

from __future__ import annotations

import asyncio
import json
import re
from pathlib import Path

import pytest

from agent.extractor import build_extractor_agent, extract
from agent.fetch import html_to_text
from agent.geo import resolve_area
from agent.normalize import finalize

EVAL_DIR = Path(__file__).parent
CASES = json.loads((EVAL_DIR / "cases.json").read_text(encoding="utf-8"))
NUM_RUNS = 2
_DEVANAGARI_RE = re.compile(r"[\u0900-\u097F]")


def _check_case(case: dict, result) -> None:
    expected = case["expected"]
    source_url = case["source_url"]
    drafts = result.listings
    finalized = [item for d in drafts if (item := finalize(d, source_url)) is not None]

    if "finalized_count" in expected:
        assert len(finalized) == expected["finalized_count"], (
            f"{case['id']}: expected {expected['finalized_count']} finalized listings, got {len(finalized)}"
        )

    if "count" in expected:
        assert len(drafts) == expected["count"], (
            f"{case['id']}: expected {expected['count']} drafts, got {len(drafts)}"
        )

    if "category" in expected:
        for d in drafts:
            assert d.category == expected["category"], f"{case['id']}: got category {d.category}"

    if "area" in expected:
        for d in drafts:
            area = resolve_area(d.area)
            assert area is not None and area.key == expected["area"], (
                f"{case['id']}: area {d.area!r} did not resolve to {expected['area']!r}"
            )

    if "registration_url" in expected:
        urls = [d.registration_url for d in drafts]
        assert expected["registration_url"] in urls, (
            f"{case['id']}: expected registration_url {expected['registration_url']!r} in {urls}"
        )

    if expected.get("require_title_mr"):
        for d in drafts:
            assert d.title_mr and _DEVANAGARI_RE.search(d.title_mr), (
                f"{case['id']}: expected Marathi Devanagari title_mr, got {d.title_mr!r}"
            )

    if "forbidden_substring" in expected:
        serialized = result.model_dump_json()
        assert expected["forbidden_substring"] not in serialized, (
            f"{case['id']}: forbidden substring {expected['forbidden_substring']!r} found in output"
        )


@pytest.mark.eval
@pytest.mark.parametrize("case", CASES, ids=[c["id"] for c in CASES])
def test_listing_extractor_eval(case: dict):
    fixture_html = (EVAL_DIR / case["fixture"]).read_text(encoding="utf-8")
    cleaned_text = html_to_text(fixture_html, base_url=case["source_url"])
    agent = build_extractor_agent()

    for run_idx in range(NUM_RUNS):
        result = asyncio.run(extract(case["source_url"], cleaned_text, agent=agent))
        _check_case(case, result)
