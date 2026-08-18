from __future__ import annotations

from fastapi import FastAPI

from app.core.config import settings

app = FastAPI(
    title=settings.app_name,
    version="0.1.0",
    description="Kinetiq API — orchestrates the content compiler pipeline.",
)


@app.get("/health", tags=["meta"])
async def health() -> dict[str, str]:
    return {"status": "ok", "service": settings.app_name, "env": settings.env}


@app.get("/", tags=["meta"])
async def root() -> dict[str, str]:
    return {"name": "kinetiq", "docs": "/docs"}
