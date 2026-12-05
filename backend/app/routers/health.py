"""Health check router."""

from fastapi import APIRouter

from ..repository import repository
from ..schemas import HealthResponse

router = APIRouter(prefix="/api", tags=["health"])


@router.get("/health", response_model=HealthResponse)
def health_check() -> HealthResponse:
    return HealthResponse(status="ok", listings=repository.count())
