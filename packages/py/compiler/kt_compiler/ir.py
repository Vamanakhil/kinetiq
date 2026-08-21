"""Build the final Content IR document from a Script + voice timing.

Durations are voice-driven: each section lasts at least `min_duration`, and grows
to fit its narration (audio + pad). The compiler then renders visuals to these
exact durations, so the video always matches the voice.
"""

from __future__ import annotations

from dataclasses import dataclass

from kt_content_brain.scoring import ContentScore, content_score
from kt_sdk.content_ir import (
    Audience,
    ContentIR,
    Hook,
    Line,
    Section,
    VisualDirective,
    VoiceDirective,
)
from kt_storyboard.plan import plan_shots

from kt_compiler.script import Script

MIN_SECTION = 2.0
VOICE_PAD = 0.7


@dataclass
class CompiledIR:
    ir: ContentIR
    section_durations: list[float]
    narration_lines: list[list[str]]  # voice lines per section
    shot_count: int


def build_ir(
    script: Script,
    narration_lines: list[list[str]],
    per_section_audio: list[float],
    audience: Audience,
    target_duration: float,
) -> CompiledIR:
    if len(narration_lines) != len(script.sections) or len(per_section_audio) != len(
        script.sections
    ):
        raise ValueError("narration/audio length must match sections")

    durations: list[float] = []
    for idx in range(len(script.sections)):
        audio = per_section_audio[idx]
        d = max(MIN_SECTION, round(audio + VOICE_PAD, 2))
        durations.append(d)
    # `target_duration` is a floor + cap: short narration is padded up to the target
    # (each section gets at least target/n), while narration that already exceeds the
    # target wins (voice-driven) — the video never cuts off mid-sentence.
    if target_duration > 0:
        n = len(durations)
        floor = max(MIN_SECTION, round(target_duration / n, 2))
        durations = [max(d, floor) for d in durations]
        deficit = target_duration - sum(durations)
        if deficit > 0.05:
            add = deficit / n
            durations = [round(d + add, 2) for d in durations]
            durations[-1] = round(durations[-1] + (target_duration - sum(durations)), 2)
    actual_duration = round(sum(durations), 2)

    sections: list[Section] = []
    for sec, dur, lines in zip(script.sections, durations, narration_lines, strict=True):
        voice = [Line(text=t) for t in lines]
        sections.append(
            Section(
                type=sec.type,
                duration=dur,
                command=sec.command,
                text=sec.text,
                repository=sec.repository,
                url=sec.url,
                value=sec.value,
                label=sec.label,
                bullets=sec.bullets,
                tone=sec.tone,
                target=sec.target,
                voice=voice,
            )
        )

    score = content_score(
        ContentScore(
            novelty=7.0,
            usefulness=8.5,
            visual_demonstrability=9.0,
            audience_relevance=8.0,
            discussion_potential=6.5,
            trend_relevance=7.5,
            search_demand=7.0,
            saturation=4.0,
        )
    )

    ir = ContentIR(
        id=script.id,
        topic=script.topic,
        audience=audience,
        duration=actual_duration,
        hook=Hook(text=script.hook, style=script.hook_style),
        sections=sections,
        voice=VoiceDirective(style="confident_technical", pace=1.0, provider="auto"),
        visual=VisualDirective(theme="kinetiq_terminal_v1", platform_profile="master"),
        fact_refs=[f"factpack/{script.id}#description", f"factpack/{script.id}#installation"],
        meta={
            "format": script.format_slug,
            "score": round(score, 2),
            "generator": "kt-compiler/deterministic",
        },
    )

    shots = plan_shots(ir, cadence=ir.visual.change_cadence)
    return CompiledIR(
        ir=ir, section_durations=durations, narration_lines=narration_lines, shot_count=len(shots)
    )
