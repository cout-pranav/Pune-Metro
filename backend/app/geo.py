"""Geographic helpers for Pune + PCMC map targeting and distance calculations."""

from __future__ import annotations

import math
from typing import Sequence

from .schemas import Listing, MapTarget

# Default Pune centre and zoom when no listings match
PUNE_CENTER: list[float] = [18.5204, 73.8567]
PUNE_DEFAULT_ZOOM: int = 11
SINGLE_RESULT_ZOOM: int = 15


def haversine_km(lat1: float, lng1: float, lat2: float, lng2: float) -> float:
    """Return great-circle distance in kilometres between two WGS84 points."""
    r_km = 6371.0
    phi1 = math.radians(lat1)
    phi2 = math.radians(lat2)
    d_phi = math.radians(lat2 - lat1)
    d_lam = math.radians(lng2 - lng1)

    a = (
        math.sin(d_phi / 2.0) ** 2
        + math.cos(phi1) * math.cos(phi2) * math.sin(d_lam / 2.0) ** 2
    )
    return 2.0 * r_km * math.atan2(math.sqrt(a), math.sqrt(1.0 - a))


def bounds_of(listings: Sequence[Listing]) -> list[list[float]]:
    """Compute [[south, west], [north, east]] bounding box for non-empty listings."""
    if not listings:
        raise ValueError("Cannot compute bounds of an empty listing sequence.")
    lats = [item.lat for item in listings]
    lngs = [item.lng for item in listings]
    return [[min(lats), min(lngs)], [max(lats), max(lngs)]]


def map_target(listings: Sequence[Listing]) -> MapTarget:
    """Compute a Leaflet map target deterministically in Python.

    - 0 results: Pune centre [18.5204, 73.8567] at zoom 11.
    - 1 result:  point at that listing's coordinates with zoom 15.
    - >1 results: bounds covering all results (or point if all share identical coords).
    """
    if not listings:
        return MapTarget(type="point", center=list(PUNE_CENTER), zoom=PUNE_DEFAULT_ZOOM)

    if len(listings) == 1:
        only = listings[0]
        return MapTarget(
            type="point",
            center=[only.lat, only.lng],
            zoom=SINGLE_RESULT_ZOOM,
        )

    bounds = bounds_of(listings)
    center = [
        round((bounds[0][0] + bounds[1][0]) / 2.0, 6),
        round((bounds[0][1] + bounds[1][1]) / 2.0, 6),
    ]
    return MapTarget(type="bounds", center=center, bounds=bounds)
