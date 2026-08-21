"""Content format library.

Each format is an ordered list of section templates the script engine instantiates.
The engine emits Content IR (see kt_sdk.content_ir).

Categories standardize the intent behind every format so the dashboard can present
them as a tab line: `demo` / `showcase` / `explainer` / `story`.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Literal, TypedDict

from kt_sdk.content_ir import SectionType

Category = Literal["demo", "showcase", "explainer", "story"]


class FormatInfo(TypedDict):
    slug: str
    name: str
    category: str
    tagline: str
    sections: list[str]


@dataclass(frozen=True)
class Format:
    slug: str
    name: str
    category: Category
    tagline: str
    hook_style: str
    structure: tuple[SectionType, ...] = field(default_factory=tuple)


def structure(*sections: SectionType) -> tuple[SectionType, ...]:
    return sections


FORMATS: tuple[Format, ...] = (
    Format(
        "terminal_trick",
        "Terminal Trick",
        "demo",
        "One command that changes how you work",
        "question",
        structure(
            "cover",
            "terminal_demo",
            "explanation",
            "merits",
            "alternatives",
            "cta",
        ),
    ),
    Format(
        "open_source_radar",
        "Open Source Radar",
        "showcase",
        "A project worth your time",
        "stat",
        structure(
            "cover",
            "project_card",
            "merits",
            "browser_shot",
            "terminal_demo",
            "alternatives",
            "cta",
        ),
    ),
    Format(
        "under_the_hood",
        "Under The Hood",
        "explainer",
        "The magic, explained",
        "paradox",
        structure(
            "cover",
            "callout",
            "terminal_demo",
            "diagram",
            "merits",
            "cta",
        ),
    ),
    Format(
        "build_log",
        "Build Log",
        "story",
        "Built in a weekend",
        "stakes",
        structure(
            "cover",
            "explanation",
            "terminal_demo",
            "merits",
            "alternatives",
            "cta",
        ),
    ),
)


def get_format(slug: str) -> Format | None:
    return next((f for f in FORMATS if f.slug == slug), None)


def format_index() -> list[FormatInfo]:
    """Serializable format list for the API/UI tab line."""
    return [
        {
            "slug": f.slug,
            "name": f.name,
            "category": f.category,
            "tagline": f.tagline,
            "sections": list(f.structure),
        }
        for f in FORMATS
    ]
