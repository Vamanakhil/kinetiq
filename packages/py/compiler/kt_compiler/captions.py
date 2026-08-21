"""SRT caption generation — deterministic, from script + section timings.

Captions come from the *script* (we authored the words), not ASR, so they are
always in sync. Each section's narration is split across its duration.
"""

from __future__ import annotations

from pathlib import Path

from kt_sdk.content_ir import ContentIR


def _ts(seconds: float) -> str:
    ms = round(seconds * 1000)
    h, ms = divmod(ms, 3_600_000)
    m, ms = divmod(ms, 60_000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def build_srt(ir: ContentIR) -> str:
    blocks: list[str] = []
    cue = 1
    cursor = 0.0
    for section in ir.sections:
        lines = [line.text for line in (section.voice or [])]
        if not lines:
            lines = [section.text or ""]
        if not any(lines):
            cursor += section.duration
            continue
        chunk = section.duration / len(lines)
        for text in lines:
            if not text.strip():
                cursor += chunk
                continue
            start = cursor
            end = min(cursor + chunk, start + section.duration)
            blocks.append(f"{cue}\n{_ts(start)} --> {_ts(end)}\n{text.strip()}\n")
            cue += 1
            cursor += chunk
        cursor = cursor if cursor >= 0 else 0
    return "\n".join(blocks)


def write_srt(ir: ContentIR, path: Path) -> None:
    path.write_text(build_srt(ir), encoding="utf-8")
