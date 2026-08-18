"""Fact pack model with per-claim provenance.

Every factual claim a script makes must resolve to a `Fact` with a `Source`.
This prevents the classic "AI confidently explains something that doesn't exist."
"""

from __future__ import annotations

from pydantic import BaseModel, Field


class Source(BaseModel):
    kind: str  # github | hn | web | docs | command_shell
    url: str
    title: str = ""
    retrieved_at: str = ""


class Fact(BaseModel):
    claim: str
    sources: list[Source] = Field(min_length=1)
    verified: bool = False
    note: str = ""


class FactPack(BaseModel):
    """Research artifact for a single content idea."""

    id: str
    project: str
    github: str | None = None
    license: str | None = None
    description: str = ""
    installation: str | None = None
    verified_facts: list[Fact] = Field(default_factory=list)
    verified_commands: list[str] = Field(default_factory=list)
    sources: list[Source] = Field(default_factory=list)

    def add_fact(self, claim: str, source: Source, verified: bool = True) -> None:
        self.verified_facts.append(Fact(claim=claim, sources=[source], verified=verified))
