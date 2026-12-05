"""Categories and listings routers."""

from typing import Literal, Optional
from urllib.parse import urlparse

import httpx
from fastapi import APIRouter, HTTPException, Query
from fastapi.responses import RedirectResponse

from ..repository import repository
from ..schemas import Category, Listing, ListingListResponse

router = APIRouter(prefix="/api", tags=["listings"])

_URL_CHECK_TIMEOUT_SECONDS = 4.0
_NOT_FOUND_STATUSES = {404, 410}


def get_platform_main_url(url: str) -> str:
    """Return the platform's main page (scheme + host + '/') for a given URL."""
    parsed = urlparse(str(url))
    return f"{parsed.scheme}://{parsed.netloc}/"


async def resolve_redirect_url(
    url: str,
    http_client: Optional[httpx.AsyncClient] = None,
) -> str:
    """Check if `url` exists; if not found (404/410) or unreachable, return the platform main page."""
    url_str = str(url)
    parsed = urlparse(url_str)
    if parsed.scheme not in {"http", "https"} or not parsed.netloc:
        raise HTTPException(status_code=400, detail="Invalid URL")

    fallback_url = get_platform_main_url(url_str)

    async def _check(client: httpx.AsyncClient) -> str:
        try:
            resp = await client.head(url_str)
            status = resp.status_code
            if status == 405:
                async with client.stream("GET", url_str) as get_resp:
                    status = get_resp.status_code
        except httpx.RequestError:
            return fallback_url

        if status in _NOT_FOUND_STATUSES:
            return fallback_url
        return url_str

    if http_client is not None:
        return await _check(http_client)

    async with httpx.AsyncClient(
        follow_redirects=True,
        timeout=_URL_CHECK_TIMEOUT_SECONDS,
        headers={"User-Agent": "SahabhagAI/1.0"},
    ) as client:
        return await _check(client)

CATEGORIES: list[Category] = [
    Category(key="reading", label_mr="वाचन", color="#2563EB", icon="book-open"),
    Category(key="running", label_mr="धावणे", color="#EA580C", icon="footprints"),
    Category(key="cycling", label_mr="सायकलिंग", color="#0891B2", icon="bike"),
    Category(key="gardens_nature", label_mr="बागा व निसर्ग", color="#16A34A", icon="trees"),
    Category(
        key="civic_volunteering",
        label_mr="नागरी स्वयंसेवा",
        color="#9333EA",
        icon="heart-handshake",
    ),
]


@router.get("/categories", response_model=list[Category])
def get_categories() -> list[Category]:
    return CATEGORIES


@router.get("/listings", response_model=ListingListResponse)
def list_listings(
    categories: Optional[str] = Query(
        default=None, description="Comma-separated category keys"
    ),
    area: Optional[str] = Query(default=None, description="Area key (e.g. kothrud)"),
    free_only: bool = Query(default=False, description="Only return free listings"),
    accessible: Optional[str] = Query(
        default=None, description="Comma-separated accessibility tags"
    ),
    day: Optional[str] = Query(default=None, description="Day substring in schedule"),
) -> ListingListResponse:
    cat_list = [c.strip() for c in categories.split(",") if c.strip()] if categories else None
    acc_list = [a.strip() for a in accessible.split(",") if a.strip()] if accessible else None

    items = repository.filter(
        categories=cat_list,
        area=area,
        free_only=free_only,
        accessible=acc_list,
        day=day,
    )
    return ListingListResponse(items=items, count=len(items))


@router.get("/listings/{listing_id}", response_model=Listing)
def get_listing(listing_id: str) -> Listing:
    item = repository.get(listing_id)
    if item is None:
        raise HTTPException(status_code=404, detail="Listing not found")
    return item


@router.get("/listings/{listing_id}/redirect")
async def redirect_listing_url(
    listing_id: str,
    target: Literal["registration", "source"] = Query(default="registration"),
) -> RedirectResponse:
    """Redirect to the listing's URL, falling back to the platform's main page if not found."""
    item = repository.get(listing_id)
    if item is None:
        raise HTTPException(status_code=404, detail="Listing not found")

    raw_url = (
        item.registration_url
        if target == "registration"
        else (item.source_url or item.registration_url)
    )
    resolved_url = await resolve_redirect_url(str(raw_url))
    return RedirectResponse(url=resolved_url, status_code=302)
