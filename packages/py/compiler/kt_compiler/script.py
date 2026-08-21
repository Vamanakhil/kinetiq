"""Script generator — topic + format + research → section content with narration.

Works fully offline (no LLM keys required). Every section carries:
  - narration: the spoken line(s) for TTS and captions (social-media-tech-influencer voice)
  - visual content: command / text / bullets / repository / url / stat / tone / target

When `research` is supplied (see kt_research.researcher), narration and visuals are
enriched with live, provenance-backed facts: real stars, real repo description, a
verified terminal command, the real install line, merit bullets, and alternatives.
Without research the generator degrades to safe templates.

The LLM path (ai-worker → script-engine) replaces this in Phase 2; the output
shape stays identical so renderers are decoupled from the generator.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Literal

from kt_research import ResearchResult
from kt_script_engine.formats import get_format
from kt_sdk.content_ir import Audience, SectionType

HookStyle = Literal["question", "stat", "paradox", "command", "stakes"]


@dataclass(frozen=True)
class PlannedSection:
    type: SectionType
    narration: str
    command: str | None = None
    text: str | None = None
    repository: str | None = None
    url: str | None = None
    value: str | None = None
    label: str | None = None
    bullets: list[str] = field(default_factory=list)
    tone: str | None = None
    target: str | None = None


@dataclass
class Script:
    id: str
    topic: str
    audience: Audience
    format_slug: str
    hook: str
    hook_style: HookStyle
    sections: list[PlannedSection] = field(default_factory=list)

    @property
    def narration_text(self) -> str:
        return " ".join(s.narration for s in self.sections)


HOOKS: dict[str, tuple[str, HookStyle]] = {
    "terminal_trick": ("Stop doing {topic} the slow way.", "question"),
    "open_source_radar": ("This open-source project will save you hours.", "stat"),
    "under_the_hood": ("You think {topic} is magic. It is not.", "paradox"),
    "build_log": ("We built {topic} in a weekend. Full log.", "stakes"),
}

# Real, safe, non-interactive usage demos — one per tool. These run at render time
# with a timeout; the output is captured and shown in the terminal animation.
DEMO_COMMANDS: dict[str, str] = {
    "uv": "uv pip install --dry-run numpy",
    "ripgrep": "echo 'the quick brown fox' | rg quick",
    "rg": "echo 'the quick brown fox' | rg quick",
    "zoxide": "zoxide query src",
    "fd": "fd -e py --max-results 8",
    "bat": "echo 'print(\"hello kinetiq\")' | bat -l python --paging=never",
    "jq": 'echo \'{"tool":"kinetiq"}\' | jq .tool',
    "fzf": "fzf --filter=kinetiq --no-sort",
    "tmux": "tmux list-sessions",
    "btop": "btop --help",
    "the_silver_searcher": "ag --version",
    "git": "git log --oneline | head -5",
}


def _split_repo(topic: str) -> tuple[str | None, str]:
    if "/" in topic and not topic.startswith("http"):
        return topic, topic.rsplit("/", 1)[-1]
    if topic.startswith("https://github.com/"):
        return topic.removeprefix("https://github.com/"), topic.rsplit("/", 1)[-1]
    return None, topic


def _spoken(n: int) -> str:
    """A number in words that macOS `say` reads naturally."""
    if n >= 1_000_000:
        return f"{n / 1_000_000:.1f} million".replace(".0", "")
    if n >= 1_000:
        return f"{round(n / 1_000)} thousand"
    return str(n)


def _compact(n: int) -> str:
    """A compact number for on-screen stats, e.g. 67.4k."""
    if n >= 1_000_000:
        return f"{n / 1_000_000:.1f}m".replace(".0m", "m")
    if n >= 1_000:
        return f"{n / 1_000:.1f}k".replace(".0k", "k")
    return str(n)


def _narration(text: str, limit: int = 150) -> str:
    """Strip markdown and clamp a snippet so TTS reads it cleanly."""
    text = re.sub(r"[`*_#\[\]()]", " ", text)
    text = " ".join(text.split())
    if len(text) > limit:
        text = text[: limit - 1].rsplit(" ", 1)[0] + "..."
    return text


def _command_lines(tool: str, format_slug: str, research: ResearchResult | None) -> str:
    """Choose a demo command: a real, non-interactive usage for the tool."""
    known = DEMO_COMMANDS.get(tool.lower())
    if known:
        return known
    if research is not None and research.command_exists and research.binary:
        return f"{research.binary} --help"
    if format_slug == "terminal_trick":
        return f"brew search {tool}"
    if format_slug == "open_source_radar":
        return f"brew info {tool}"
    return "git log --oneline | head -5"


def plan_sections(
    format_slug: str,
    topic: str,
    research: ResearchResult | None = None,
) -> list[PlannedSection]:
    fmt = get_format(format_slug)
    if fmt is None:
        raise ValueError(f"unknown format: {format_slug}")
    repo, tool = _split_repo(topic)
    r = research
    repo_info = r.repo if r else None
    repo_label = f"{repo_info.owner}/{repo_info.name}" if repo_info else (repo or tool)
    merits = r.merits if r else []
    alts = r.alternatives if r else []

    def make(stype: SectionType) -> PlannedSection:
        if stype == "cover":
            return PlannedSection(
                type=stype,
                text=fmt.tagline,
                repository=tool,
                narration=f"Kinetiq. {fmt.name}. {fmt.tagline}.",
                tone="brand",
            )
        if stype == "terminal_demo":
            command = _command_lines(tool, format_slug, r)
            narration = f"Here is the whole trick. Watch the terminal closely — {command}."
            return PlannedSection(type=stype, command=command, narration=narration)
        if stype == "explanation":
            if repo_info and repo_info.description:
                text = _narration(repo_info.description)
                narration = (
                    f"Here is what makes {tool} special. {text}."
                    if not text.endswith(".")
                    else f"Here is what makes {tool} special. {text}"
                )
            else:
                text = f"{tool} removes the busywork so you can stay in the terminal."
                narration = f"{tool} removes the busywork, so you can stay in the terminal."
            return PlannedSection(type=stype, text=text, narration=narration)
        if stype == "project_card":
            if repo_info and repo_info.stars:
                narration = (
                    f"You are looking at {repo_label}. "
                    f"{_spoken(repo_info.stars)} stars on GitHub. Open source, "
                    "and honestly, it just works."
                )
            else:
                narration = (
                    f"You are looking at {repo_label}. Open source, battle-tested, and free."
                )
            return PlannedSection(
                type=stype,
                repository=repo_label,
                narration=narration,
            )
        if stype == "browser_shot":
            if repo_info:
                url = repo_info.url
            else:
                url = f"https://github.com/{repo}" if repo else f"https://github.com/{tool}"
            trending = bool(r and r.hn and r.hn.points >= 50)
            narration = (
                "Trending on Hacker News right now."
                if trending
                else "The docs are clean, and the README tells the truth."
            )
            return PlannedSection(type=stype, url=url, narration=narration)
        if stype == "diagram":
            return PlannedSection(
                type=stype,
                text=f"{tool} -> instant jump",
                narration="Under the hood, it ranks your history by frequency and recency. "
                "Every jump is instant.",
            )
        if stype == "stat":
            if repo_info and repo_info.stars:
                value, label = _compact(repo_info.stars), "stars on GitHub"
                narration = f"{_spoken(repo_info.stars)} stars on GitHub, and climbing."
            elif repo_info and repo_info.forks:
                value, label = _compact(repo_info.forks), "forks on GitHub"
                narration = f"Forked {_spoken(repo_info.forks)} times, and growing."
            else:
                value, label = "10x", "faster in practice"
                narration = "Ten times faster, in a single line."
            return PlannedSection(
                type=stype,
                value=value,
                label=label,
                narration=narration,
            )
        if stype == "merits":
            if merits:
                spoken = " ".join(
                    f"{_narration(m, 90)}." if not m.endswith(".") else _narration(m, 90)
                    for m in merits[:2]
                )
                narration = f"Why {tool}? {spoken}"
                text = f"Why {tool} is great"
                return PlannedSection(
                    type=stype,
                    text=text,
                    bullets=merits[:4],
                    narration=narration,
                )
            return PlannedSection(
                type=stype,
                text=f"Why {tool} is great",
                bullets=[f"{tool} is fast", f"{tool} is reliable", f"{tool} is free"],
                narration=f"Why {tool}? It is fast, reliable, and completely free.",
            )
        if stype == "alternatives":
            if alts:
                names = [a.name for a in alts[:2]]
                narration = (
                    f"Love {tool}? Then try {names[0]} or {names[-1]}. "
                    "Different tools, same job — pick your flavor."
                )
                return PlannedSection(
                    type=stype,
                    text="Try these too",
                    bullets=[a.name for a in alts[:4]],
                    narration=narration,
                )
            return PlannedSection(
                type=stype,
                text="Try these too",
                bullets=[tool],
                narration=f"Want more like {tool}? Subscribe, and we will keep the finds coming.",
            )
        if stype == "callout":
            if r and r.install_command:
                text = f"Install: {r.install_command}"
                narration = f"Get it with: {r.install_command}."
            elif repo_info and repo_info.latest_release:
                text = f"Latest release: {repo_info.latest_release}"
                narration = f"Latest release, {repo_info.latest_release}."
            else:
                text = f"Pro tip: alias {tool} to a keybind and never reach for cd again."
                narration = f"Pro tip: bind {tool} to a key and never type a full path again."
            return PlannedSection(
                type=stype,
                text=text,
                tone="tip",
                narration=narration,
            )
        # cta
        return PlannedSection(
            type=stype,
            text=f"Follow for more {tool}-level speedups.",
            target="channel",
            narration=f"Follow for more {tool}-level speedups.",
        )

    return [make(s) for s in fmt.structure]


def generate_script(
    topic: str,
    format_slug: str,
    audience: Audience,
    research: ResearchResult | None = None,
) -> Script:
    fmt = get_format(format_slug)
    if fmt is None:
        raise ValueError(f"unknown format: {format_slug}")
    hook, hook_style = HOOKS[fmt.slug]
    _, tool = _split_repo(topic)
    return Script(
        id=f"idea_{abs(hash((topic, format_slug))) % 100000:05d}",
        topic=topic,
        audience=audience,
        format_slug=format_slug,
        hook=hook.format(topic=tool),
        hook_style=hook_style,
        sections=plan_sections(format_slug, topic, research),
    )
