"""ADK query_agent (Margdarshak) + InMemoryRunner helper + simple/keyword fallbacks."""

from __future__ import annotations

import asyncio
import logging
from pathlib import Path
from typing import Any, Optional
from uuid import uuid4

from google.adk.agents import LlmAgent
from google.adk.runners import InMemoryRunner
from google.genai import Client, types

from ...config import settings
from ...repository import repository
from ...schemas import SearchFilters

logger = logging.getLogger(__name__)

APP_NAME = "sahabhag_query_agent"
USER_ID = "citizen"
DEFAULT_TIMEOUT_SECONDS = 15.0

PERSONA_PATH = Path(__file__).resolve().parents[1] / "personas" / "query_agent.md"


def load_persona() -> str:
    """Load the Margdarshak persona instructions from Markdown."""
    return PERSONA_PATH.read_text(encoding="utf-8")


def filter_listings(
    categories: Optional[list[str]] = None,
    area: Optional[str] = None,
    day: Optional[str] = None,
    free_only: bool = False,
    accessible: Optional[list[str]] = None,
) -> dict[str, Any]:
    """Filter Pune + PCMC community listings using the shared repository."""
    matches = repository.filter(
        categories=categories,
        area=area,
        free_only=free_only,
        accessible=accessible,
        day=day,
    )
    return {
        "count": len(matches),
        "items": [
            {
                "id": item.id,
                "title": item.title_mr or item.title,
                "category": item.category,
                "area": item.area,
                "cost": item.cost,
            }
            for item in matches[:10]
        ],
    }


def build_query_agent(
    model: Optional[str] = None,
    thinking_level: Optional[str] = None,
) -> LlmAgent:
    """Construct the Margdarshak ADK LlmAgent."""
    return LlmAgent(
        name="query_agent",
        model=model or settings.query_model,
        instruction=load_persona(),
        tools=[filter_listings],
        output_schema=SearchFilters,
        generate_content_config=types.GenerateContentConfig(
            thinking_config=types.ThinkingConfig(
                thinking_level=thinking_level or settings.query_thinking,
            ),
        ),
    )


# Exported for ADK AgentEvaluator (`agent_module="app.agents.query_agent"`)
root_agent = build_query_agent()

# One shared InMemoryRunner; each request gets a fresh session ID.
_runner = InMemoryRunner(agent=root_agent, app_name=APP_NAME)


def format_query_prompt(query: str) -> str:
    """Wrap untrusted user text inside <query> tags."""
    return f"<query>{query.strip()}</query>"


async def _run_agent_once(prompt: str) -> SearchFilters:
    session_id = f"search-{uuid4().hex}"
    session = await _runner.session_service.create_session(
        app_name=APP_NAME,
        user_id=USER_ID,
        session_id=session_id,
    )
    message = types.Content(
        role="user",
        parts=[types.Part.from_text(text=prompt)],
    )

    final_text = ""
    async for event in _runner.run_async(
        user_id=USER_ID,
        session_id=session.id,
        new_message=message,
    ):
        if event.content and event.content.parts:
            text_parts = [
                p.text for p in event.content.parts if getattr(p, "text", None)
            ]
            if text_parts:
                final_text = "".join(text_parts)
        if event.is_final_response() and final_text:
            break

    if not final_text.strip():
        raise ValueError("Empty response from query_agent")

    return SearchFilters.model_validate_json(final_text.strip())


async def run_query_agent(
    query: str,
    *,
    timeout: float = DEFAULT_TIMEOUT_SECONDS,
) -> SearchFilters:
    """Run the shared InMemoryRunner with a fresh session and 15s timeout."""
    prompt = format_query_prompt(query)
    return await asyncio.wait_for(_run_agent_once(prompt), timeout=timeout)


async def run_simple_search(
    query: str,
    *,
    timeout: float = DEFAULT_TIMEOUT_SECONDS,
) -> SearchFilters:
    """Fallback SEARCH_MODE=simple: single google-genai structured-output call."""
    prompt = format_query_prompt(query)
    client = Client()

    def _call_genai() -> str:
        response = client.models.generate_content(
            model=settings.query_model,
            contents=prompt,
            config=types.GenerateContentConfig(
                system_instruction=load_persona(),
                response_mime_type="application/json",
                response_schema=SearchFilters,
                thinking_config=types.ThinkingConfig(
                    thinking_level=settings.query_thinking,
                ),
            ),
        )
        return (response.text or "").strip()

    raw_json = await asyncio.wait_for(asyncio.to_thread(_call_genai), timeout=timeout)
    if not raw_json:
        raise ValueError("Empty response from simple search model")
    return SearchFilters.model_validate_json(raw_json)


# ---------------------------------------------------------------------------
# Keyword fallback (P1.9) when the LLM times out or fails
# ---------------------------------------------------------------------------

_CATEGORY_KEYWORDS: dict[str, tuple[str, ...]] = {
    "reading": ("वाचन", "पुस्तक", "ग्रंथालय", "book", "read", "reading", "library", "literature"),
    "running": ("धावणे", "धावण्या", "धाव", "मॅरेथॉन", "run", "running", "jog", "marathon"),
    "cycling": ("सायकल", "सायकलिंग", "cycle", "cycling", "bike", "ride"),
    "gardens_nature": ("बाग", "बागे", "निसर्ग", "पक्षी", "टेकडी", "उद्यान", "garden", "park", "nature", "bird", "walk", "tekdi"),
    "civic_volunteering": ("स्वयंसेवा", "नागरी", "स्वच्छता", "नदी", "volunteer", "civic", "cleanup", "clean-up", "tree"),
}

_DAY_KEYWORDS: dict[str, tuple[str, ...]] = {
    "monday": ("सोमवार", "monday"),
    "tuesday": ("मंगळवार", "tuesday"),
    "wednesday": ("बुधवार", "wednesday"),
    "thursday": ("गुरुवार", "thursday"),
    "friday": ("शुक्रवार", "friday"),
    "saturday": ("शनिवार", "saturday"),
    "sunday": ("रविवार", "sunday"),
}

_ACCESSIBILITY_KEYWORDS: dict[str, tuple[str, ...]] = {
    "beginner_friendly": ("नवशिक्या", "beginner"),
    "women_only": ("महिला", "women", "ladies"),
    "senior_friendly": ("ज्येष्ठ", "वयोवृद्ध", "senior", "elderly"),
    "kid_friendly": ("मुल", "लहान मुले", "kid", "child", "children"),
    "wheelchair_accessible": ("व्हीलचेअर", "wheelchair"),
}

_FREE_KEYWORDS: tuple[str, ...] = ("मोफत", "निःशुल्क", "फ्री", "free")


def keyword_fallback_filters(query: str) -> SearchFilters:
    """Deterministic keyword matcher used when the model times out or errors."""
    q_lower = query.lower()

    categories = [
        cat
        for cat, words in _CATEGORY_KEYWORDS.items()
        if any(word in q_lower for word in words)
    ]

    matched_area: Optional[str] = None
    for area_entry in repository.areas():
        candidates = [
            str(area_entry.get("key", "")).replace("_", " "),
            str(area_entry.get("name_en", "")),
            str(area_entry.get("name_mr", "")),
            *[str(a) for a in area_entry.get("aliases", [])],
        ]
        if any(c and c.lower() in q_lower for c in candidates):
            matched_area = str(area_entry["key"])
            break

    matched_day: Optional[str] = None
    for day_key, words in _DAY_KEYWORDS.items():
        if any(word in q_lower for word in words):
            matched_day = day_key
            break

    free_only = any(word in q_lower for word in _FREE_KEYWORDS)

    accessible = [
        tag
        for tag, words in _ACCESSIBILITY_KEYWORDS.items()
        if any(word in q_lower for word in words)
    ]

    return SearchFilters(
        categories=categories,
        area=matched_area,
        day=matched_day,
        free_only=free_only,
        accessible=accessible,
    )
