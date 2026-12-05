"""Categories and listings routers."""

from typing import Optional
from fastapi import APIRouter, HTTPException, Query

from ..repository import repository
from ..schemas import Category, Listing, ListingListResponse

router = APIRouter(prefix="/api", tags=["listings"])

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
