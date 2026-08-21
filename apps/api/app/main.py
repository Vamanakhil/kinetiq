from __future__ import annotations

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.core.config import settings
from app.routers import compile as compile_router

app = FastAPI(
    title=settings.app_name,
    version="0.1.0",
    description="Kinetiq API — orchestrates the content compiler pipeline.",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "http://localhost:3100",
        "http://127.0.0.1:3100",
    ],
    allow_origin_regex=r"https?://(localhost|127\.0\.0\.1|192\.168\.\d{1,3}\.\d{1,3}|10\.\d{1,3}\.\d{1,3}\.\d{1,3}|100\.\d{1,3}\.\d{1,3}\.\d{1,3}|\[fd[0-9a-f:]+\])(:\d+)?",
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(compile_router.router)

settings.compile_output_dir.mkdir(parents=True, exist_ok=True)
app.mount("/output", StaticFiles(directory=settings.compile_output_dir), name="output")


@app.get("/health", tags=["meta"])
async def health() -> dict[str, str]:
    return {"status": "ok", "service": settings.app_name, "env": settings.env}


@app.get("/", tags=["meta"])
async def root() -> dict[str, str]:
    return {"name": "kinetiq", "docs": "/docs", "compile": "/api/compile"}
