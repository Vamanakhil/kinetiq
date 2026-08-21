"""Tests for the script engine: formats, hooks, sections, research enrichment."""

from __future__ import annotations

import pytest
from kt_compiler.script import generate_script, plan_sections
from kt_research import Alternative, RepoInfo, ResearchResult
from kt_script_engine.formats import FORMATS, format_index, get_format


def test_format_catalog_is_standardized() -> None:
    index = format_index()
    assert len(index) == 4
    assert all(f["category"] in {"demo", "showcase", "explainer", "story"} for f in index)
    assert all(f["tagline"] for f in index)
    assert all(f["name"] for f in index)
    # merits are standardized across the catalog; alternatives in every format
    # except the explainer (under_the_hood), which stays focused
    assert all("merits" in f["sections"] for f in index)
    assert sum("alternatives" in f["sections"] for f in index) == 3


def test_get_format_roundtrip() -> None:
    for f in FORMATS:
        assert get_format(f.slug) is f
    assert get_format("nope") is None


@pytest.mark.parametrize("slug", [f.slug for f in FORMATS])
def test_generate_script_structure(slug: str) -> None:
    script = generate_script("zoxide", slug, audience="linux-developers")
    fmt = get_format(slug)
    assert fmt is not None
    assert script.hook and script.hook_style in {"question", "stat", "paradox", "command", "stakes"}
    assert len(script.sections) == len(fmt.structure)
    assert all(s.narration for s in script.sections)


def test_plan_sections_include_merits_and_alternatives() -> None:
    research = ResearchResult(
        topic="zoxide",
        repo=RepoInfo(
            owner="ajeetdsouza",
            name="zoxide",
            url="https://github.com/ajeetdsouza/zoxide",
            description="A smarter cd for your terminal",
            language="Rust",
            license="MIT",
            stars=38000,
            forks=1800,
            open_issues=100,
            created_at="2020-01-01T00:00:00Z",
            pushed_at="2026-08-01T00:00:00Z",
        ),
        merits=["Written in Rust", "Ranked by frequency and recency", "Shell completions"],
        alternatives=[
            Alternative(name="cd", url="https://github.com/skywind3000/cd", note="zero deps"),
            Alternative(name="autojump", url="https://github.com/wting/autojump", note="classic"),
        ],
    )
    sections = plan_sections("open_source_radar", "zoxide", research)
    kinds = [s.type for s in sections]
    assert "merits" in kinds
    assert "alternatives" in kinds
    merits = next(s for s in sections if s.type == "merits")
    alternatives = next(s for s in sections if s.type == "alternatives")
    assert merits.bullets
    assert merits.narration.startswith("Why zoxide?")
    assert alternatives.bullets == ["cd", "autojump"]
    assert "cd" in alternatives.narration


def test_script_degrades_without_research() -> None:
    sections = plan_sections("terminal_trick", "ripgrep", None)
    assert sections
    assert all(s.narration for s in sections)
    merits = next((s for s in sections if s.type == "merits"), None)
    assert merits is not None and merits.bullets  # safe template bullets
