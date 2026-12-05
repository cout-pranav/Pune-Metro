"""Pydantic data contracts for the Sahabhag AI data agent."""

from __future__ import annotations

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field, field_validator

Category = Literal[
    "reading",
    "running",
    "cycling",
    "gardens_nature",
    "civic_volunteering",
]

Cost = Literal["free", "paid", "unknown"]

AccessibilityTag = Literal[
    "beginner_friendly",
    "women_only",
    "senior_friendly",
    "kid_friendly",
    "wheelchair_accessible",
]


class ListingDraft(BaseModel):
    """Model-extracted listing before geocoding, ID generation, and final validation."""

    title: str = Field(..., min_length=1)
    title_mr: str | None = None
    category: Category
    description: str = Field(..., min_length=1)
    area: str = Field(..., min_length=1)
    venue: str | None = None
    schedule: str | None = None
    cost: Cost = "unknown"
    accessibility_tags: list[AccessibilityTag] = Field(default_factory=list)
    registration_url: str | None = None
    source_url: str | None = None
    confidence: float = Field(..., ge=0.0, le=1.0)


class ExtractionResult(BaseModel):
    """Structured output returned by the listing_extractor ADK agent."""

    listings: list[ListingDraft] = Field(default_factory=list)


class Listing(BaseModel):
    """Finalized, map-ready community listing stored in data/listings.json."""

    id: str = Field(..., min_length=1)
    title: str = Field(..., min_length=1)
    title_mr: str | None = None
    category: Category
    description: str = Field(..., min_length=1)
    area: str = Field(..., min_length=1)
    venue: str | None = None
    lat: float
    lng: float
    schedule: str | None = None
    cost: Cost = "unknown"
    accessibility_tags: list[AccessibilityTag] = Field(default_factory=list)
    registration_url: str
    source_url: str
    last_verified_at: datetime
    confidence: float = Field(..., ge=0.0, le=1.0)

    @field_validator("registration_url", "source_url")
    @classmethod
    def _validate_http_url(cls, value: str) -> str:
        if not value or not (value.startswith("http://") or value.startswith("https://")):
            raise ValueError("URL must start with http:// or https://")
        return value
