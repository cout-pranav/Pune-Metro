"""FastAPI application entrypoint for Sahabhag AI."""

from contextlib import asynccontextmanager
from typing import AsyncIterator

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .config import settings
from .repository import repository
from .routers import health, listings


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
