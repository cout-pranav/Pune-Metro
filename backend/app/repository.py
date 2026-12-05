"""In-memory listings repository backed by data/listings.json (swappable for PostGIS in Phase 7)."""

from __future__ import annotations

import json
import logging
from pathlib import Path
from typing import Any, Optional

from .schemas import Listing

logger = logging.getLogger(__name__)

# Pune + PCMC bounding box: (south, west, north, east)
PUNE_BBOX = (18.40, 73.70, 18.75, 74.05)


def _in_pune_bbox(lat: float, lng: float) -> bool:
    south, west, north, east = PUNE_BBOX
    return south <= lat <= north and west <= lng <= east


class ListingRepository:
    """Data access layer for community listings and Pune/PCMC areas."""

    def __init__(self) -> None:
        self._listings: list[Listing] = []
        self._by_id: dict[str, Listing] = {}
        self._areas: list[dict[str, Any]] = []

    def load(self, data_dir: Path | str) -> None:
        """Load listings.json and areas.json from data_dir into memory."""
        base = Path(data_dir)
        listings_file = base / "listings.json"
        areas_file = base / "areas.json"

        loaded_listings: list[Listing] = []
        if listings_file.exists():
            raw = json.loads(listings_file.read_text(encoding="utf-8"))
            for item in raw:
                try:
                    listing = Listing.model_validate(item)
                except Exception as exc:
                    logger.warning("Skipping invalid listing %s: %s", item.get("id"), exc)
                    continue
                if not _in_pune_bbox(listing.lat, listing.lng):
                    logger.warning("Dropping listing outside Pune+PCMC bbox: %s", listing.id)
                    continue
                loaded_listings.append(listing)
        else:
            logger.warning("listings.json not found at %s", listings_file)

        self._listings = loaded_listings
        self._by_id = {item.id: item for item in loaded_listings}

        if areas_file.exists():
            self._areas = json.loads(areas_file.read_text(encoding="utf-8"))
        else:
            self._areas = []

    def all(self) -> list[Listing]:
        return list(self._listings)

    def count(self) -> int:
        return len(self._listings)

    def get(self, listing_id: str) -> Optional[Listing]:
        return self._by_id.get(listing_id)

    def areas(self) -> list[dict[str, Any]]:
        return list(self._areas)

    def filter(
        self,
        categories: Optional[list[str]] = None,
        area: Optional[str] = None,
        free_only: bool = False,
        accessible: Optional[list[str]] = None,
        day: Optional[str] = None,
    ) -> list[Listing]:
        results = self._listings

        if categories:
            cat_set = {c.strip().lower() for c in categories if c.strip()}
            if cat_set:
                results = [item for item in results if item.category in cat_set]

        if area:
            area_norm = area.strip().lower()
            results = [item for item in results if item.area.lower() == area_norm]

        if free_only:
            results = [item for item in results if item.cost == "free"]

        if accessible:
            acc_set = {a.strip().lower() for a in accessible if a.strip()}
            if acc_set:
                results = [
                    item
                    for item in results
                    if acc_set.issubset(set(item.accessibility_tags))
                ]

        if day:
            day_norm = day.strip().lower()
            results = [
                item
                for item in results
                if item.schedule and day_norm in item.schedule.lower()
            ]

        return list(results)


# Shared repository instance loaded at FastAPI startup
repository = ListingRepository()
