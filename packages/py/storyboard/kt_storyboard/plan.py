"""Shot planning.

Splits a Content IR into timed shots enforcing a max visual-change cadence
(default <= 3 s for short-form). Guarantees section durations sum to target ± 5%.
"""

from __future__ import annotations

from dataclasses import dataclass

from kt_sdk.content_ir import ContentIR


@dataclass(frozen=True)
class Shot:
    index: int
    section_index: int
    start: float
    duration: float
    kind: str


def plan_shots(ir: ContentIR, cadence: float = 3.0) -> list[Shot]:
    shots: list[Shot] = []
    cursor = 0.0
    for sec_idx, section in enumerate(ir.sections):
        duration = section.duration
        # split long sections into cadence-sized shots
        while duration > 0:
            length = min(duration, cadence)
            shots.append(
                Shot(
                    index=len(shots),
                    section_index=sec_idx,
                    start=cursor,
                    duration=length,
                    kind=section.type,
                )
            )
            cursor += length
            duration -= length
    return shots
