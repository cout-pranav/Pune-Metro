"""Tests for health, categories, listings endpoints, and ListingRepository."""

import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

# Ensure `backend` is importable when running `pytest tests/backend` from repo root
_BACKEND_DIR = str(Path(__file__).resolve().parents[2] / "backend")
if _BACKEND_DIR not in sys.path:
    sys.path.insert(0, _BACKEND_DIR)

from app.main import app  # noqa: E402
from app.repository import ListingRepository, PUNE_BBOX  # noqa: E402


@pytest.fixture(scope="module")
def client() -> TestClient:
    with TestClient(app) as test_client:
        yield test_client


def test_health_endpoint(client: TestClient) -> None:
    resp = client.get("/api/health")
    assert resp.status_code == 200
    body = resp.json()
    assert body["status"] == "ok"
    assert isinstance(body["listings"], int)
    assert body["listings"] > 0


def test_categories_endpoint(client: TestClient) -> None:
    resp = client.get("/api/categories")
    assert resp.status_code == 200
    categories = resp.json()
    keys = [c["key"] for c in categories]
    assert keys == [
        "reading",
        "running",
        "cycling",
        "gardens_nature",
        "civic_volunteering",
    ]
    for cat in categories:
        assert cat["label_mr"]
        assert cat["color"].startswith("#")
        assert cat["icon"]


def test_list_all_listings(client: TestClient) -> None:
    resp = client.get("/api/listings")
    assert resp.status_code == 200
    body = resp.json()
    assert body["count"] == len(body["items"])
    assert body["count"] > 0
    south, west, north, east = PUNE_BBOX
    for item in body["items"]:
        assert south <= item["lat"] <= north
        assert west <= item["lng"] <= east
        assert item["registration_url"].startswith(("http://", "https://"))


def test_filter_listings_by_category(client: TestClient) -> None:
    resp = client.get("/api/listings", params={"categories": "running"})
    assert resp.status_code == 200
    body = resp.json()
    assert body["count"] > 0
    assert all(item["category"] == "running" for item in body["items"])


def test_filter_listings_by_multiple_categories(client: TestClient) -> None:
    resp = client.get("/api/listings", params={"categories": "reading,running"})
    assert resp.status_code == 200
    body = resp.json()
    assert body["count"] > 0
    assert all(item["category"] in {"reading", "running"} for item in body["items"])


def test_filter_listings_by_area_and_free_only(client: TestClient) -> None:
    resp = client.get("/api/listings", params={"area": "kothrud", "free_only": True})
    assert resp.status_code == 200
    body = resp.json()
    assert body["count"] > 0
    for item in body["items"]:
        assert item["area"] == "kothrud"
        assert item["cost"] == "free"


def test_get_listing_by_id_and_404(client: TestClient) -> None:
    all_items = client.get("/api/listings").json()["items"]
    first_id = all_items[0]["id"]

    resp = client.get(f"/api/listings/{first_id}")
    assert resp.status_code == 200
    assert resp.json()["id"] == first_id

    missing = client.get("/api/listings/nonexistent-id-12345")
    assert missing.status_code == 404


def test_repository_drops_out_of_bounds_listing(tmp_path: Path) -> None:
    import json

    listings = [
        {
            "id": "inside-pune",
            "title": "Pune Runners",
            "category": "running",
            "description": "Morning run",
            "area": "kothrud",
            "lat": 18.5074,
            "lng": 73.8077,
            "cost": "free",
            "accessibility_tags": ["beginner_friendly"],
            "registration_url": "https://example.com/pune",
            "source_url": "https://example.com/pune",
        },
        {
            "id": "outside-mumbai",
            "title": "Mumbai Runners",
            "category": "running",
            "description": "Marine Drive run",
            "area": "mumbai",
            "lat": 19.0760,
            "lng": 72.8777,
            "cost": "free",
            "accessibility_tags": [],
            "registration_url": "https://example.com/mumbai",
            "source_url": "https://example.com/mumbai",
        },
    ]
    (tmp_path / "listings.json").write_text(json.dumps(listings), encoding="utf-8")

    repo = ListingRepository()
    repo.load(tmp_path)
    assert repo.count() == 1
    assert repo.get("inside-pune") is not None
    assert repo.get("outside-mumbai") is None
