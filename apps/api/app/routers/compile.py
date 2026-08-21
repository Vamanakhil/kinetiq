"""Compiler API — POST /api/compile runs the pipeline in the background; poll the
job for stage-by-stage progress and grab the rendered video + report on completion.
"""

from __future__ import annotations

import threading
from concurrent.futures import ThreadPoolExecutor
from typing import Any, Literal
from uuid import uuid4

from app.core.config import settings
from fastapi import APIRouter, HTTPException
from kt_compiler.pipeline import compile_topic
from kt_script_engine.formats import FormatInfo, format_index
from kt_sdk.content_ir import Audience
from pydantic import BaseModel, Field

Format = Literal["terminal_trick", "open_source_radar", "under_the_hood", "build_log"]

router = APIRouter(prefix="/api/compile", tags=["compile"])

JobStatus = Literal["queued", "running", "done", "failed"]


class CompileRequest(BaseModel):
    topic: str = Field(min_length=1, max_length=120)
    format: Format = "terminal_trick"
    audience: Audience = "linux-developers"
    duration: float = Field(default=30.0, gt=5, le=180)
    enrich: bool = True
    sources: list[str] = Field(default_factory=list)


class Job(BaseModel):
    id: str
    status: JobStatus = "queued"
    stage: str = ""
    progress: list[str] = Field(default_factory=list)
    error: str | None = None
    output: dict[str, Any] = Field(default_factory=dict)
    report: dict[str, Any] | None = None

    model_config = {"extra": "allow"}


_JOBS: dict[str, Job] = {}
_LOCK = threading.Lock()
_EXECUTOR = ThreadPoolExecutor(max_workers=1)


def _slug(topic: str) -> str:
    keep = "".join(c if c.isalnum() or c in "._-" else "-" for c in topic).lower()
    return keep.strip("-_") or "topic"


def _run_job(job_id: str, req: CompileRequest) -> None:
    job = _JOBS[job_id]
    job.status = "running"
    outdir = settings.compile_output_dir / _slug(req.topic)

    def progress(stage: str) -> None:
        job.stage = stage
        job.progress.append(stage)

    try:
        result = compile_topic(
            req.topic,
            outdir,
            format_slug=req.format,
            audience=req.audience,
            target_duration=req.duration,
            enrich=req.enrich,
            sources=tuple(req.sources),
            progress=progress,
        )
        job.stage = "done"
        job.status = "done"
        job.output = {
            "video": f"/output/{_slug(req.topic)}/video.mp4",
            "thumbnail": f"/output/{_slug(req.topic)}/thumbnail.png",
            "captions": f"/output/{_slug(req.topic)}/captions.srt",
            "ir": f"/output/{_slug(req.topic)}/ir.json",
            "report": f"/output/{_slug(req.topic)}/report.json",
            "fact_pack": f"/output/{_slug(req.topic)}/factpack.json",
            "topic": req.topic,
            "duration": result.ir.duration,
        }
        if result.research is not None:
            r = result.research
            job.output["research"] = {
                "enriched": bool(r.sources),
                "repo": r.repo.name if r.repo else None,
                "stars": r.repo.stars if r.repo else 0,
                "binary": r.binary,
                "command_exists": r.command_exists,
                "verified_commands": r.verified_commands,
                "hn_points": r.hn.points if r.hn else 0,
                "news": len(r.news),
                "sources": len(r.sources),
                "errors": r.errors,
            }
        job.report = result.report
    except Exception as exc:
        job.status = "failed"
        job.stage = "error"
        job.error = str(exc)


@router.post("", response_model=Job)
async def create_compile(req: CompileRequest) -> Job:
    job_id = str(uuid4())
    job = Job(id=job_id)
    with _LOCK:
        _JOBS[job_id] = job
    _EXECUTOR.submit(_run_job, job_id, req)
    return job


@router.get("/formats")
async def get_formats() -> list[FormatInfo]:
    return format_index()


@router.get("/{job_id}", response_model=Job)
async def get_compile(job_id: str) -> Job:
    job = _JOBS.get(job_id)
    if job is None:
        raise HTTPException(status_code=404, detail="job not found")
    return job
