"""FastAPI application entrypoint for Sahabhag AI."""

from contextlib import asynccontextmanager
from pathlib import Path
from typing import AsyncIterator

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from .config import settings
from .repository import repository
from .routers import health, listings, search, voice


@asynccontextmanager
async def lifespan(_app: FastAPI) -> AsyncIterator[None]:
    repository.load(settings.data_path)
    yield


app = FastAPI(
    title="Sahabhag AI",
    description="Marathi-first civic community discovery API for Pune + PCMC",
    version="0.1.0",
    lifespan=lifespan,
)

if settings.allowed_origins_list:
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.allowed_origins_list,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

app.include_router(health.router)
app.include_router(listings.router)
app.include_router(search.router)
app.include_router(voice.router)

# Static SPA serving (Phase 2 — P2.1): serve built React app when static/ exists
_STATIC_DIR = Path(__file__).resolve().parents[1] / "static"


def _configure_spa(target_app: FastAPI, static_dir: Path) -> None:
    if not static_dir.is_dir():
        return

    assets_dir = static_dir / "assets"
    if assets_dir.is_dir():
        target_app.mount("/assets", StaticFiles(directory=assets_dir), name="assets")

    index_file = static_dir / "index.html"

    @target_app.get("/{full_path:path}", include_in_schema=False)
    async def spa_fallback(full_path: str) -> FileResponse:
        if full_path == "api" or full_path.startswith("api/"):
            raise HTTPException(status_code=404, detail="Not Found")

        candidate = (static_dir / full_path).resolve()
        if (
            full_path
            and candidate.is_file()
            and static_dir.resolve() in candidate.parents
        ):
            return FileResponse(candidate)

        if index_file.is_file():
            return FileResponse(index_file)
        raise HTTPException(status_code=404, detail="Not Found")


_configure_spa(app, _STATIC_DIR)
