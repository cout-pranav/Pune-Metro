"""POST /api/search endpoint powered by the Margdarshak query agent."""

from __future__ import annotations

import logging
from typing import Optional

from fastapi import APIRouter

from ..agents.query_agent.agent import (
    keyword_fallback_filters,
    run_query_agent,
    run_simple_search,
)
from ..config import settings
from ..geo import map_target
from ..repository import repository
from ..schemas import SearchFilters, SearchRequest, SearchResponse

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api", tags=["search"])

_CATEGORY_LABELS_MR: dict[str, str] = {
    "reading": "वाचन",
    "running": "धावणे",
    "cycling": "सायकलिंग",
    "gardens_nature": "बागा व निसर्ग",
    "civic_volunteering": "नागरी स्वयंसेवा",
}

_DEVANAGARI_DIGITS = str.maketrans("0123456789", "०१२३४५६७८९")


def _to_marathi_digits(value: int) -> str:
    return str(value).translate(_DEVANAGARI_DIGITS)


def _area_label_mr(area_key: Optional[str]) -> Optional[str]:
    if not area_key:
        return None
    norm = area_key.strip().lower()
    for entry in repository.areas():
        if str(entry.get("key", "")).lower() == norm:
            return str(entry.get("name_mr") or entry.get("name_en") or area_key)
    return area_key


def _build_summary_mr(
    filters: SearchFilters,
    count: int,
    *,
    used_fallback: bool = False,
) -> str:
    area_mr = _area_label_mr(filters.area)
    cat_labels = [_CATEGORY_LABELS_MR[c] for c in filters.categories if c in _CATEGORY_LABELS_MR]
    cat_phrase = ", ".join(cat_labels)

    if count == 0:
        if area_mr and cat_phrase:
            base = f"{area_mr}मध्ये {cat_phrase} गट सापडले नाहीत."
        elif area_mr:
            base = f"{area_mr}मध्ये कोणताही गट सापडला नाही."
        elif cat_phrase:
            base = f"पुण्यात {cat_phrase} गट सापडले नाहीत."
        else:
            base = "आपल्या शोधासाठी पुण्यात कोणताही गट सापडला नाही."
    else:
        num_mr = _to_marathi_digits(count)
        location_part = f"{area_mr}मध्ये " if area_mr else "पुण्यात "
        cat_part = f"{cat_phrase} " if cat_phrase else ""
        noun = "गट सापडला" if count == 1 else "गट सापडले"
        base = f"{location_part}{num_mr} {cat_part}{noun}."

    if used_fallback:
        return f"{base} (साध्या शोधाद्वारे निकाल दाखवले आहेत.)"
    return base


@router.post("/search", response_model=SearchResponse)
async def search_listings(payload: SearchRequest) -> SearchResponse:
    """Turn a Marathi / mixed query into filters, matching listings, and a map target."""
    used_fallback = False
    try:
        if settings.search_mode.strip().lower() == "simple":
            filters = await run_simple_search(payload.query)
        else:
            filters = await run_query_agent(payload.query)
    except Exception as exc:
        logger.warning("Query model failed (%s); falling back to keyword search.", exc)
        filters = keyword_fallback_filters(payload.query)
        used_fallback = True

    items = repository.filter(
        categories=filters.categories or None,
        area=filters.area,
        free_only=filters.free_only,
        accessible=filters.accessible or None,
        day=filters.day,
    )
    target = map_target(items)
    summary_mr = _build_summary_mr(filters, len(items), used_fallback=used_fallback)

    return SearchResponse(
        filters=filters,
        items=items,
        summary_mr=summary_mr,
        map_target=target,
    )
