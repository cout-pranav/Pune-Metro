"""ADK-based structured listing extractor (Sankalak)."""

from __future__ import annotations

import logging
from pathlib import Path
from uuid import uuid4

from google.adk.agents import LlmAgent
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types
from pydantic import ValidationError

from agent.config import EXTRACT_MODEL, EXTRACT_THINKING
from agent.schemas import ExtractionResult

logger = logging.getLogger(__name__)

APP_NAME = "sahabhag_data_agent"
PERSONA_PATH = Path(__file__).resolve().parent / "personas" / "listing_extractor.md"


def load_persona() -> str:
    """Load the Sankalak persona instruction from Markdown."""
    return PERSONA_PATH.read_text(encoding="utf-8")


def build_extractor_agent(
    model: str = EXTRACT_MODEL,
    thinking_level: str = EXTRACT_THINKING,
) -> LlmAgent:
    """Create the tool-less ADK LlmAgent configured for ExtractionResult JSON."""
    return LlmAgent(
        name="listing_extractor",
        model=model,
        instruction=load_persona(),
        output_schema=ExtractionResult,
        tools=[],
        generate_content_config=types.GenerateContentConfig(
            thinking_config=types.ThinkingConfig(thinking_level=thinking_level),
        ),
    )


def _format_user_prompt(url: str, text: str) -> str:
    return f"Source URL: {url}\n<page>\n{text}\n</page>"


async def _run_once(agent: LlmAgent, prompt: str) -> str:
    session_service = InMemorySessionService()
    runner = Runner(agent=agent, app_name=APP_NAME, session_service=session_service)
    user_id = "data_agent"
    session_id = f"extract-{uuid4().hex}"

    session = await session_service.create_session(
        app_name=APP_NAME,
        user_id=user_id,
        session_id=session_id,
    )

    message = types.Content(
        role="user",
        parts=[types.Part.from_text(text=prompt)],
    )

    final_text = ""
    async for event in runner.run_async(
        user_id=user_id,
        session_id=session.id,
        new_message=message,
    ):
        if event.content and event.content.parts:
            text_parts = [p.text for p in event.content.parts if getattr(p, "text", None)]
            if text_parts:
                final_text = "".join(text_parts)
        if event.is_final_response() and final_text:
            break

    return final_text.strip()


async def extract(
    url: str,
    text: str,
    *,
    agent: LlmAgent | None = None,
) -> ExtractionResult:
    """Extract structured listings from cleaned page text.

    Retries once on Pydantic ValidationError, then skips and returns an empty result.
    """
    active_agent = agent or build_extractor_agent()
    prompt = _format_user_prompt(url, text)

    for attempt in range(2):
        try:
            raw_json = await _run_once(active_agent, prompt)
            if not raw_json:
                raise ValueError("Empty response from extractor agent")
            return ExtractionResult.model_validate_json(raw_json)
        except (ValidationError, ValueError) as exc:
            if attempt == 0:
                logger.warning(
                    "Validation error extracting %s (attempt 1/2): %s — retrying once.",
                    url,
                    exc,
                )
            else:
                logger.warning(
                    "Validation error extracting %s (attempt 2/2): %s — skipping.",
                    url,
                    exc,
                )
        except Exception as exc:
            logger.warning("Extractor failed for %s: %s — skipping.", url, exc)
            break

    return ExtractionResult(listings=[])
