"""Content IR types (Pydantic mirror of packages/ts/content-ir Zod schemas).

Keep this module in parity with the TypeScript schema — CI enforces a conformance
test on shared fixtures (tests/fixtures/ir/*.json).
"""

from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, Field

Audience = Literal["linux-developers", "dev-tools-users", "backend-engineers", "general"]
SectionType = Literal[
    "cover",
    "terminal_demo",
    "explanation",
    "project_card",
    "browser_shot",
    "diagram",
    "stat",
    "callout",
    "cta",
    "merits",
    "alternatives",
]
Provider = Literal["auto", "kokoro", "miso", "fish", "elevenlabs"]


class Hook(BaseModel):
    text: str
    style: Literal["question", "stat", "paradox", "command", "stakes"]


class Delivery(BaseModel):
    energy: float = Field(ge=0, le=1)
    pause_after: float = Field(ge=0, default=0.0)
    emphasis: list[str] = Field(default_factory=list)


class Line(BaseModel):
    text: str
    delivery: Delivery | None = None


class Section(BaseModel):
    type: SectionType
    duration: float = Field(gt=0)
    # type-specific fields (command, text, repository, url, value, ...)
    command: str | None = None
    text: str | None = None
    repository: str | None = None
    url: str | None = None
    action: str | None = None
    kind: str | None = None
    value: str | None = None
    label: str | None = None
    tone: str | None = None
    target: str | None = None
    options: dict[str, Any] | None = None
    bullets: list[str] = Field(default_factory=list)
    unverified: bool = False
    voice: list[Line] | None = None


class VoiceDirective(BaseModel):
    style: Literal["confident_technical", "curious", "calm", "story"]
    pace: float = Field(ge=0.8, le=1.3, default=1.0)
    provider: Provider = "auto"
    voice_id: str | None = None


class VisualDirective(BaseModel):
    theme: str = "kinetiq_terminal_v1"
    caption_style: str = "kinetiq_captions_v1"
    change_cadence: float = Field(gt=0, default=2.6)
    transitions: Literal["cut", "fade", "slide"] = "cut"
    platform_profile: Literal["master", "youtube", "instagram", "tiktok"] = "master"


class ContentIR(BaseModel):
    """Top-level Content IR document (schema v1.0)."""

    schema_version: Literal["1.0"] = "1.0"
    id: str
    topic: str
    audience: Audience
    duration: float = Field(gt=0)
    hook: Hook
    sections: list[Section] = Field(min_length=1)
    voice: VoiceDirective = VoiceDirective(style="confident_technical")
    visual: VisualDirective = VisualDirective()
    fact_refs: list[str] = Field(default_factory=list)
    meta: dict[str, Any] = Field(default_factory=dict)
