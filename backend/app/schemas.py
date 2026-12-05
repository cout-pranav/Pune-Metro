"""Pydantic API models for Sahabhag AI."""

from typing import Literal, Optional
from pydantic import BaseModel, Field, HttpUrl

CategoryKey = Literal[
    "reading",
    "running",
    "cycling",
    "gardens_nature",
    "civic_volunteering",
]

CostType = Literal["free", "paid", "unknown"]

AccessibilityTag = Literal[
    "beginner_friendly",
    "women_only",
    "senior_friendly",
    "kid_friendly",
    "wheelchair_accessible",
]


class Listing(BaseModel):
    id: str
    title: str
    title_mr: Optional[str] = None
    category: CategoryKey
    description: str
    area: str
    venue: Optional[str] = None
    lat: float
    lng: float
    schedule: Optional[str] = None
    cost: CostType = "unknown"
    accessibility_tags: list[AccessibilityTag] = Field(default_factory=list)
    registration_url: HttpUrl
    source_url: HttpUrl
    last_verified_at: Optional[str] = None
    confidence: Optional[float] = None
    distance_km: Optional[float] = None


class ListingListResponse(BaseModel):
    items: list[Listing]
    count: int


class Category(BaseModel):
    key: CategoryKey
    label_mr: str
    color: str
    icon: str


class HealthResponse(BaseModel):
    status: str = "ok"
    listings: int


class SearchRequest(BaseModel):
    query: str = Field(..., min_length=1, max_length=300)


class SearchFilters(BaseModel):
    categories: list[CategoryKey] = Field(default_factory=list)
    area: Optional[str] = None
    day: Optional[str] = None
    free_only: bool = False
    accessible: list[AccessibilityTag] = Field(default_factory=list)


class MapTarget(BaseModel):
    type: Literal["point", "bounds"]
    center: Optional[list[float]] = None
    bounds: Optional[list[list[float]]] = None
    zoom: Optional[int] = None


class SearchResponse(BaseModel):
    filters: SearchFilters
    items: list[Listing]
    summary_mr: str
    map_target: MapTarget
