"""Pipeline orchestrator — topic → rendered video in an output directory.

Stages (each reports progress via a callback):
  0. research     live GitHub / HN / news enrichment (optional, degrades offline)
  1. script       deterministic script generation (enriched when research is present)
  2. voice        narration synthesis (macOS `say`) + timing
  3. ir           Content IR build + QA validation
  4. render       per-section clips (vhs / ffmpeg cards)
  5. captions     SRT from script + timings
  6. assemble     concat + mux audio + subtitle track
  7. thumbnail   frame extraction
  8. export      ir.json / factpack.json / report.json / metadata.json
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass, field
from pathlib import Path

from kt_research import ResearchResult, research_topic
from kt_sdk.content_ir import Audience, ContentIR

from kt_compiler import assemble, captions
from kt_compiler import render as renderer
from kt_compiler.ir import build_ir
from kt_compiler.report import build_fact_pack, build_report, write_json
from kt_compiler.script import generate_script
from kt_compiler.voice import VoiceTrack, probe_duration, synth_narration

ProgressFn = Callable[[str], None]


@dataclass
class CompileResult:
    outdir: Path
    ir: ContentIR
    video: Path
    thumbnail: Path
    captions_path: Path
    report: dict[str, object] = field(default_factory=dict)
    research: ResearchResult | None = None


def _noop(_: str) -> None:
    pass


def compile_topic(
    topic: str,
    outdir: Path,
    *,
    format_slug: str = "terminal_trick",
    audience: Audience = "linux-developers",
    target_duration: float = 30.0,
    enrich: bool = True,
    sources: tuple[str, ...] = (),
    progress: ProgressFn = _noop,
) -> CompileResult:
    outdir.mkdir(parents=True, exist_ok=True)
    workdir = outdir / ".work"
    workdir.mkdir(parents=True, exist_ok=True)

    research: ResearchResult | None = None
    if enrich:
        progress("research")
        try:
            research = research_topic(topic, sources=sources, progress=progress)
        except Exception as exc:  # never let enrichment sink a compile
            research = None
            progress(f"research-failed ({exc})")

    progress("script")
    script = generate_script(topic, format_slug, audience, research)
    narration_lines = [[s.narration] for s in script.sections]

    progress("voice")
    section_tracks: list[list[VoiceTrack]] = []
    for idx, lines in enumerate(narration_lines):
        section_tracks.append(synth_narration(lines, idx, workdir))
    audio_per_section = [sum(t.duration for t in tracks) for tracks in section_tracks]

    progress("ir")
    compiled = build_ir(script, narration_lines, audio_per_section, audience, target_duration)
    ir = compiled.ir

    progress("render")
    section_clips: list[Path] = []
    for idx, section in enumerate(ir.sections):
        section_clips.append(renderer.render_section(section, workdir, idx))

    progress("captions")
    captions_path = outdir / "captions.srt"
    captions.write_srt(ir, captions_path)

    progress("assemble")
    joined_video = workdir / "joined.mp4"
    assemble.concat_sections(section_clips, workdir / "video.txt", joined_video)
    audio_tracks = [t.audio_path for tracks in section_tracks for t in tracks]
    joined_audio = workdir / "joined.aac"
    if audio_tracks:
        assemble.concat_audio(audio_tracks, workdir, joined_audio)
        video_seconds = probe_duration(joined_video)
        narration_seconds = sum(audio_per_section)
        if video_seconds - narration_seconds > 1.5:
            bed = assemble.build_ambient_bed(video_seconds, workdir)
            mixed = workdir / "mixed.aac"
            assemble.duck_mix(bed, joined_audio, mixed)
            joined_audio = mixed
    video = outdir / "video.mp4"
    assemble.mux(joined_video, joined_audio, captions_path, video)

    progress("thumbnail")
    thumbnail = outdir / "thumbnail.png"
    assemble.extract_thumbnail(video, thumbnail)

    progress("export")
    narration_seconds = sum(audio_per_section)
    report = build_report(ir, video, narration_seconds)
    build_fact_pack(ir, outdir, research)
    write_json(outdir, "ir.json", ir.model_dump())
    write_json(outdir, "report.json", report)
    write_json(
        outdir,
        "metadata.json",
        {
            "topic": topic,
            "format": format_slug,
            "audience": audience,
            "target_duration": target_duration,
            "research": _research_meta(research),
            "output": {
                "video": "video.mp4",
                "thumbnail": "thumbnail.png",
                "captions": "captions.srt",
            },
            "commands": {"terminal": "pillow-animated", "ffmpeg": True, "resolution": "2160x3840"},
        },
    )
    progress("done")

    return CompileResult(
        outdir=outdir,
        ir=ir,
        video=video,
        thumbnail=thumbnail,
        captions_path=captions_path,
        report=report,
        research=research,
    )


def _research_meta(research: ResearchResult | None) -> dict[str, object]:
    if research is None:
        return {"enriched": False, "reason": "disabled"}
    return {
        "enriched": bool(research.sources),
        "repo": research.repo.name if research.repo else None,
        "stars": research.repo.stars if research.repo else 0,
        "binary": research.binary,
        "command_exists": research.command_exists,
        "verified_commands": research.verified_commands,
        "install_command": research.install_command,
        "hn_points": research.hn.points if research.hn else 0,
        "news": len(research.news),
        "sources": [s.model_dump() for s in research.sources],
        "errors": research.errors,
        "retrieved_at": research.retrieved_at,
    }
