"""Tests for IR duration budgeting (target floor + voice cap, R5)."""

from __future__ import annotations

from kt_compiler.ir import MIN_SECTION, build_ir
from kt_compiler.script import PlannedSection, Script


def _script(section_count: int) -> Script:
    sections = [PlannedSection(type="cta", narration=f"line {i}") for i in range(section_count)]
    return Script(
        id="test",
        topic="zoxide",
        audience="linux-developers",
        format_slug="terminal_trick",
        hook="hook",
        hook_style="question",
        sections=sections,
    )


def test_short_narration_pads_up_to_target() -> None:
    script = _script(5)
    audio = [2.0] * 5  # narration totals 10s
    compiled = build_ir(
        script, [[s.narration] for s in script.sections], audio, "linux-developers", 30.0
    )
    assert compiled.ir.duration == 30.0  # floor padded to the requested target
    assert all(d >= 6.0 for d in compiled.section_durations)
    assert sum(compiled.section_durations) == 30.0


def test_long_narration_wins_voice_driven_cap() -> None:
    script = _script(5)
    audio = [10.0] * 5  # narration totals 50s, over a 20s target
    compiled = build_ir(
        script, [[s.narration] for s in script.sections], audio, "linux-developers", 20.0
    )
    # never cut off narration: every section fits its voice + pad
    for d, a in zip(compiled.section_durations, audio, strict=True):
        assert d >= round(a + 0.4, 2)
    assert compiled.ir.duration > 20.0
    assert sum(compiled.section_durations) == compiled.ir.duration


def test_min_section_floor_without_target() -> None:
    script = _script(3)
    compiled = build_ir(
        script, [[s.narration] for s in script.sections], [0.1, 0.1, 0.1], "linux-developers", 0.0
    )
    assert all(d >= MIN_SECTION for d in compiled.section_durations)


def test_bullets_flow_through_to_sections() -> None:
    script = Script(
        id="t",
        topic="ripgrep",
        audience="linux-developers",
        format_slug="terminal_trick",
        hook="h",
        hook_style="question",
        sections=[
            PlannedSection(type="merits", narration="Why ripgrep?", bullets=["fast", "reliable"])
        ],
    )
    compiled = build_ir(script, [["Why ripgrep?"]], [2.0], "linux-developers", 0.0)
    section = compiled.ir.sections[0]
    assert section.type == "merits"
    assert section.bullets == ["fast", "reliable"]
