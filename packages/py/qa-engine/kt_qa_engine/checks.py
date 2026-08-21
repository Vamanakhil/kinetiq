"""Technical QA checks.

Checks against a render report (resolution, fps, duration, codec, audio presence,
clipping, black frames, missing assets, caption overflow, safe zones, file size)
and voice QA (duration budget vs narration length).

Semantic QA (LLM: narration↔visual match, facts, CTA, hook strength) is implemented in
ai-worker using the LLM router; this module defines the result model both use.
"""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class CheckResult:
    name: str
    passed: bool
    detail: str = ""


@dataclass
class RenderReport:
    resolution: str = ""
    fps: int = 0
    duration: float = 0.0
    codec: str = ""
    has_audio: bool = False
    audio_clipped: bool = False
    black_frames: int = 0
    missing_assets: list[str] = field(default_factory=list)
    caption_overflow: bool = False
    file_size_bytes: int = 0


def run_technical_qa(report: RenderReport, min_duration: float = 20.0) -> list[CheckResult]:
    checks: list[CheckResult] = [
        CheckResult(
            "resolution",
            report.resolution.startswith("1080x1920") or report.resolution.startswith("2160x3840"),
        ),
        CheckResult("fps", report.fps >= 24),
        CheckResult(
            "duration", min_duration <= report.duration <= 90.0, detail=f"{report.duration:.1f}s"
        ),
        CheckResult("codec_h264", report.codec.startswith("h264")),
        CheckResult("audio_present", report.has_audio),
        CheckResult("audio_clipping", not report.audio_clipped),
        CheckResult("no_black_frames", report.black_frames == 0),
        CheckResult(
            "no_missing_assets", not report.missing_assets, detail=", ".join(report.missing_assets)
        ),
        CheckResult("caption_safe", not report.caption_overflow),
        CheckResult("file_size", report.file_size_bytes <= 20 * 1024 * 1024),
    ]
    return checks


def run_voice_qa(
    narration_seconds: float, target_duration: float, tolerance: float = 0.12
) -> CheckResult:
    ratio = narration_seconds / target_duration
    passed = abs(ratio - 1.0) <= tolerance
    return CheckResult(
        "voice_budget", passed, detail=f"{narration_seconds:.1f}s vs {target_duration:.1f}s"
    )
