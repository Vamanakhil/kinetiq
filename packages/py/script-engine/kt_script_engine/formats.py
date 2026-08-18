"""Content format library.

Each format is a ordered list of section templates the script engine instantiates.
The engine emits Content IR (see kt_sdk.content_ir).
"""

from __future__ import annotations

from dataclasses import dataclass, field

from kt_sdk.content_ir import SectionType


@dataclass(frozen=True)
class Format:
    slug: str
    name: str
    hook_style: str
    structure: tuple[SectionType, ...] = field(default_factory=tuple)


def structure(*sections: SectionType) -> tuple[SectionType, ...]:
    return sections


FORMATS: tuple[Format, ...] = (
    Format(
        "terminal_trick",
        "Terminal Trick",
        "question",
        structure("terminal_demo", "explanation", "terminal_demo", "callout", "cta"),
    ),
    Format(
        "open_source_radar",
        "Open Source Radar",
        "stat",
        structure("project_card", "explanation", "browser_shot", "terminal_demo", "cta"),
    ),
    Format(
        "under_the_hood",
        "Under The Hood",
        "paradox",
        structure("callout", "terminal_demo", "diagram", "explanation", "cta"),
    ),
    Format(
        "build_log",
        "Build Log",
        "stakes",
        structure("explanation", "terminal_demo", "terminal_demo", "stat", "cta"),
    ),
)


def get_format(slug: str) -> Format | None:
    return next((f for f in FORMATS if f.slug == slug), None)
