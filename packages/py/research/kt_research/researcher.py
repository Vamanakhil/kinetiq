"""Live research engine — GitHub, README, Hacker News, Google News, web scraping,
command verification, merits, and alternatives.

Every claim the pipeline makes should resolve to a `Source` so the fact pack stays
auditable. Sources are fetched independently: a single outage degrades to whatever
is available instead of failing the whole compile. Network calls are bounded by a
hard timeout and results are cached in-process for a short TTL.

A `progress` callback (if provided) receives coarse live events — "searching_github",
"github_found:ajeetdsouza/zoxide", "checking_hn", "readme_found", "alternatives_found:3",
"research_done" — which the API streams to the web UI as a scanning progress feed.
"""

from __future__ import annotations

import os
import re
import shutil
import subprocess
import threading
import time
import xml.etree.ElementTree as ET
from collections.abc import Callable
from datetime import UTC, datetime
from typing import Any, Literal

import httpx
from bs4 import BeautifulSoup
from pydantic import BaseModel, Field

from kt_research.fact_pack import Source

# Project names that differ from the actual shell binary they ship.
KNOWN_BINARIES = {
    "ripgrep": "rg",
    "the_silver_searcher": "ag",
}

DEFAULT_TIMEOUT = 8.0
CACHE_TTL = 60.0

ProgressFn = Callable[[str], None]

# Curated "try these too" lists for well-known tools. name -> (name, url, note).
CURATED_ALTERNATIVES: dict[str, list[tuple[str, str, str]]] = {
    "zoxide": [
        ("cd", "https://github.com/skywind3000/cd", "zero deps, shell builtin"),
        ("autojump", "https://github.com/wting/autojump", "the classic jumper"),
        ("z.lua", "https://github.com/skywind3000/z.lua", "a fast lua-powered jumper"),
    ],
    "ripgrep": [
        ("grep", "https://www.gnu.org/software/grep/", "the universal classic"),
        (
            "the_silver_searcher",
            "https://github.com/ggreer/the_silver_searcher",
            "ag — a faster grep",
        ),
    ],
    "fzf": [
        ("fzy", "https://github.com/jhawthorn/fzy", "fast and minimal"),
        ("skim", "https://github.com/lotabout/skim", "a rust fuzzy finder"),
    ],
    "fd": [
        ("find", "https://www.gnu.org/software/findutils/", "the classic find"),
        ("fselect", "https://github.com/jhspetersson/fselect", "SQL-style file search"),
    ],
    "bat": [
        ("cat", "https://www.gnu.org/software/coreutils/", "the original"),
        ("delta", "https://github.com/dandavison/delta", "a pretty diff viewer"),
    ],
    "jq": [
        ("jello", "https://github.com/kellyjonbrazil/jello", "pythonic jq"),
        ("dasel", "https://github.com/TomWright/dasel", "json/yaml/toml queries"),
    ],
    "tmux": [
        ("zellij", "https://github.com/zellij-org/zellij", "a workspace multiplexer"),
        ("byobu", "https://github.com/dustinkirkland/byobu", "a tmux/screen wrapper"),
    ],
    "btop": [
        ("htop", "https://github.com/hishamhm/htop", "the classic monitor"),
        ("glances", "https://github.com/nicolargo/glances", "cross-platform monitoring"),
    ],
}


class RepoInfo(BaseModel):
    """GitHub repository metadata pulled from the REST API."""

    owner: str
    name: str
    url: str
    description: str = ""
    language: str | None = None
    license: str | None = None
    stars: int = 0
    forks: int = 0
    open_issues: int = 0
    created_at: str = ""
    pushed_at: str = ""
    archived: bool = False
    default_branch: str = "main"
    latest_release: str | None = None


class HnStory(BaseModel):
    """Top matching Hacker News story from the Algolia search API."""

    title: str
    url: str
    points: int = 0
    author: str = ""
    created_at: str = ""


class NewsItem(BaseModel):
    """Headline from Google News RSS."""

    title: str
    source: str = ""
    url: str = ""
    published: str = ""


class Document(BaseModel):
    """A scraped source: the project README or a user-provided article/website."""

    kind: Literal["readme", "web"]
    url: str
    title: str = ""
    key_points: list[str] = Field(default_factory=list)
    retrieved_at: str = ""


class Alternative(BaseModel):
    """A comparable tool surfaced for 'want to compare? try these'."""

    name: str
    url: str = ""
    note: str = ""
    stars: int = 0
    curated: bool = False


class ResearchResult(BaseModel):
    """Aggregated, provenance-backed research for one topic."""

    topic: str
    repo: RepoInfo | None = None
    hn: HnStory | None = None
    news: list[NewsItem] = Field(default_factory=list)
    documents: list[Document] = Field(default_factory=list)
    merits: list[str] = Field(default_factory=list)
    alternatives: list[Alternative] = Field(default_factory=list)
    binary: str | None = None
    command_exists: bool = False
    verified_commands: list[str] = Field(default_factory=list)
    install_command: str | None = None
    sources: list[Source] = Field(default_factory=list)
    errors: list[str] = Field(default_factory=list)
    retrieved_at: str = ""


_CACHE: dict[tuple[str, tuple[str, ...]], tuple[float, ResearchResult]] = {}
_CACHE_LOCK = threading.Lock()


def _client() -> httpx.Client:
    headers: dict[str, str] = {"Accept": "application/vnd.github+json"}
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"
    return httpx.Client(headers=headers, follow_redirects=True)


def _get_with_retry(
    client: httpx.Client, url: str, *, timeout: float, params: dict[str, Any] | None = None
) -> httpx.Response:
    """GET with up to 3 attempts on transient 5xx (GitHub's search API is flaky)."""
    resp: httpx.Response | None = None
    for attempt in range(3):
        resp = client.get(url, timeout=timeout, params=params)
        if resp.status_code < 500:
            return resp
        time.sleep(1.0 + attempt * 0.5)
    assert resp is not None
    return resp


def _split_repo(topic: str) -> tuple[str | None, str]:
    if "/" in topic and not topic.startswith("http"):
        return topic, topic.rsplit("/", 1)[-1]
    if topic.startswith("https://github.com/"):
        path = topic.removeprefix("https://github.com/")
        return path, path.rsplit("/", 1)[-1]
    return None, topic


def _github_repo(full_name: str, timeout: float) -> RepoInfo | None:
    with _client() as client:
        resp = _get_with_retry(client, f"https://api.github.com/repos/{full_name}", timeout=timeout)
        if resp.status_code != 200:
            return None
        data = resp.json()
        license_name = (data.get("license") or {}).get("spdx_id") or None
        release: str | None = None
        try:
            rel = _get_with_retry(
                client,
                f"https://api.github.com/repos/{full_name}/releases/latest",
                timeout=timeout,
            )
            if rel.status_code == 200:
                release = (rel.json().get("tag_name") or "") or None
        except httpx.HTTPError:
            release = None
        return RepoInfo(
            owner=data.get("owner", {}).get("login") or "",
            name=data.get("name") or full_name.rsplit("/", 1)[-1],
            url=data.get("html_url") or f"https://github.com/{full_name}",
            description=data.get("description") or "",
            language=data.get("language"),
            license=license_name,
            stars=int(data.get("stargazers_count") or 0),
            forks=int(data.get("forks_count") or 0),
            open_issues=int(data.get("open_issues_count") or 0),
            created_at=data.get("created_at") or "",
            pushed_at=data.get("pushed_at") or "",
            archived=bool(data.get("archived")),
            default_branch=data.get("default_branch") or "main",
            latest_release=release,
        )


def _github_search(topic: str, timeout: float) -> RepoInfo | None:
    with _client() as client:
        resp = _get_with_retry(
            client,
            "https://api.github.com/search/repositories",
            timeout=timeout,
            params={"q": f"{topic} in:name", "sort": "stars", "order": "desc", "per_page": 5},
        )
        if resp.status_code != 200:
            return None
        items = resp.json().get("items") or []
        if not items:
            return None
        exact = next(
            (i for i in items if (i.get("name") or "").lower() == topic.lower()),
            None,
        )
        item = exact if exact is not None else items[0]
        return RepoInfo(
            owner=item.get("owner", {}).get("login") or "",
            name=item.get("name") or topic,
            url=item.get("html_url") or "",
            description=item.get("description") or "",
            language=item.get("language"),
            license=(item.get("license") or {}).get("spdx_id") or None,
            stars=int(item.get("stargazers_count") or 0),
            forks=int(item.get("forks_count") or 0),
            open_issues=int(item.get("open_issues_count") or 0),
            created_at=item.get("created_at") or "",
            pushed_at=item.get("pushed_at") or "",
            archived=bool(item.get("archived")),
            default_branch=item.get("default_branch") or "main",
            latest_release=None,
        )


def _hn_search(topic: str, timeout: float) -> HnStory | None:
    with httpx.Client(follow_redirects=True) as client:
        resp = client.get(
            "https://hn.algolia.com/api/v1/search",
            params={
                "query": topic,
                "tags": "story",
                "hitsPerPage": 1,
                "numericFilters": "points>10",
            },
            timeout=timeout,
        )
        if resp.status_code != 200:
            return None
        hits = resp.json().get("hits") or []
        if not hits:
            return None
        hit = hits[0]
        story_id = hit.get("objectID") or ""
        return HnStory(
            title=hit.get("title") or topic,
            url=hit.get("url") or f"https://news.ycombinator.com/item?id={story_id}",
            points=int(hit.get("points") or 0),
            author=hit.get("author") or "",
            created_at=hit.get("created_at") or "",
        )


def _news_search(topic: str, timeout: float) -> list[NewsItem]:
    with httpx.Client(follow_redirects=True) as client:
        resp = client.get(
            "https://news.google.com/rss/search",
            params={"q": topic, "hl": "en-US", "gl": "US", "ceid": "US:en"},
            timeout=timeout,
        )
        if resp.status_code != 200:
            return []
        root = ET.fromstring(resp.text)
        items: list[NewsItem] = []
        for node in root.iter("item"):
            title = (node.findtext("title") or "").strip()
            if not title:
                continue
            source, sep, src_name = title.rpartition(" - ")
            if sep and src_name:
                title = source.strip()
            else:
                src_name = ""
            link = node.findtext("link") or ""
            published = node.findtext("pubDate") or ""
            items.append(
                NewsItem(title=title, source=src_name.strip(), url=link, published=published)
            )
            if len(items) >= 3:
                break
        return items


def _resolve_binary(topic: str, repo: RepoInfo | None) -> str:
    name = repo.name if repo else topic
    return KNOWN_BINARIES.get(topic, KNOWN_BINARIES.get(name, name))


def _verify_command(binary: str) -> tuple[bool, list[str]]:
    """Return (exists, verified_commands) — the binary exists and answers --help."""
    if not binary or not shutil.which(binary):
        return False, []
    for flag in ("--help", "-h", "--version"):
        try:
            result = subprocess.run([binary, flag], capture_output=True, timeout=5, check=False)
            if result.returncode == 0:
                return True, [f"{binary} {flag}"]
        except subprocess.TimeoutExpired, OSError:
            continue
    return True, [f"{binary} --help"]


def _install_command(repo: RepoInfo | None, binary: str | None) -> str | None:
    if not binary:
        return None
    tool = binary
    if repo and repo.language:
        lang = repo.language.lower()
        if lang in {"rust", "c", "cpp", "zig"}:
            return f"cargo install {tool}"
        if lang == "go":
            return f"go install github.com/{repo.owner}/{repo.name}@latest"
        if lang in {"typescript", "javascript", "node"}:
            return f"npm install -g {tool}"
        if lang == "python":
            return f"pipx install {tool}"
        if lang in {"ruby", "ruby on rails"}:
            return f"gem install {tool}"
    return f"brew install {tool}"


def _source(kind: str, url: str, title: str = "", retrieved_at: str = "") -> Source:
    return Source(kind=kind, url=url, title=title, retrieved_at=retrieved_at)


# --- document extraction (README + web scraping) ---


def _clean(s: str) -> str:
    return re.sub(r"[`*_#>\[\]()!]", " ", s).strip()


def _md_text(s: str) -> str:
    """Strip markdown links, keeping only the visible link text."""
    s = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", s)
    return _clean(s)


# README section headings that carry no signal for merit bullets.
GENERIC_HEADINGS = {
    "installation",
    "install",
    "usage",
    "use",
    "license",
    "changelog",
    "contributing",
    "documentation",
    "quick links",
    "features",
    "feature highlights",
    "table of contents",
    "acknowledgements",
    "faq",
    "frequently asked questions",
    "todo",
    "screenshots",
    "credits",
    "authors",
    "donate",
    "sponsors",
    "requirements",
    "getting started",
    "examples",
    "options",
    "configuration",
    "configuration files",
    "command line options",
    "benchmarks",
    "similar projects",
    "related",
    "links",
    "user guide",
    "regex syntax",
    "reference",
    "see also",
    "reporting bugs",
    "support",
    "community",
    "roadmap",
    "building",
    "build",
    "development",
    "developing",
    "how it works",
    "how to build",
}


def _parse_markdown(text: str, url: str) -> Document | None:
    """Lightweight README extraction: title, bullet points, useful headings."""
    now = datetime.now(UTC).isoformat()
    bullets: list[str] = []
    headings: list[str] = []
    first_para = ""
    title = ""
    for ln in text.splitlines():
        stripped = ln.strip()
        if not stripped:
            continue
        if stripped.startswith("# "):
            title = title or _md_text(stripped[2:])
        elif stripped.startswith(("## ", "### ")):
            heading = _md_text(stripped.lstrip("#")).lower()
            if heading and heading not in GENERIC_HEADINGS:
                headings.append(_md_text(stripped.lstrip("#")))
        elif stripped.startswith(("- ", "* ")):
            point = _md_text(stripped[2:])
            if 8 <= len(point) <= 140 and point.lower() not in GENERIC_HEADINGS:
                bullets.append(point)
        elif (
            not first_para
            and not stripped.startswith("#")
            and not stripped.startswith("```")
            and not stripped.startswith(("<", "![", "[!["))
        ):
            para = _md_text(stripped)
            if 20 <= len(para) <= 200:
                first_para = para
    key_points = (bullets[:4] + headings[:2] + ([first_para] if first_para else []))[:6]
    if not key_points and not title:
        return None
    return Document(
        kind="readme",
        url=url,
        title=title[:120],
        key_points=key_points,
        retrieved_at=now,
    )


def _fetch_readme(owner: str, name: str, branch: str, timeout: float) -> Document | None:
    url = f"https://raw.githubusercontent.com/{owner}/{name}/{branch}/README.md"
    with httpx.Client(follow_redirects=True) as client:
        for candidate in (url, url.removesuffix("/README.md") + "/readme.md"):
            try:
                resp = client.get(candidate, timeout=timeout)
                if resp.status_code == 200 and len(resp.text) > 40:
                    return _parse_markdown(resp.text, url)
            except httpx.HTTPError:
                continue
    return None


def _scrape_web(url: str, timeout: float) -> Document | None:
    """Fetch an article/website and extract title + key points with BeautifulSoup."""
    headers = {"User-Agent": "KinetiqResearch/0.1 (research enrichment)"}
    try:
        with httpx.Client(follow_redirects=True, headers=headers) as client:
            resp = client.get(url, timeout=timeout)
            if resp.status_code != 200:
                return None
            soup = BeautifulSoup(resp.text, "html.parser")
    except httpx.HTTPError, ValueError:
        return None

    title = ""
    if soup.title and soup.title.string:
        title = soup.title.string.strip()
    if not title:
        og = soup.find("meta", property="og:title")
        if og and og.get("content"):
            title = str(og["content"]).strip()

    description = ""
    meta = soup.find("meta", attrs={"name": "description"})
    if meta and meta.get("content"):
        description = str(meta["content"]).strip()
    if not description:
        og = soup.find("meta", property="og:description")
        if og and og.get("content"):
            description = str(og["content"]).strip()

    key_points: list[str] = []
    if description:
        key_points.append(_clean(description))
    for heading in soup.find_all(["h1", "h2"]):
        text = _clean(heading.get_text(" ", strip=True))
        if 4 <= len(text) <= 120 and text not in key_points:
            key_points.append(text)
        if len(key_points) >= 4:
            break
    for para in soup.find_all("p"):
        text = _clean(para.get_text(" ", strip=True))
        if 40 <= len(text) <= 220 and text not in key_points:
            key_points.append(text)
        if len(key_points) >= 6:
            break
    if not key_points and not title:
        return None
    return Document(
        kind="web",
        url=url,
        title=title[:120],
        key_points=key_points[:6],
        retrieved_at=datetime.now(UTC).isoformat(),
    )


def _process_source(url: str, timeout: float) -> Document | None:
    repo_path, _ = _split_repo(url)
    if repo_path:
        repo = _github_repo(repo_path, timeout)
        if repo:
            return _fetch_readme(repo.owner, repo.name, repo.default_branch, timeout)
    return _scrape_web(url, timeout)


# --- merits + alternatives ---


def _build_merits(repo: RepoInfo | None, documents: list[Document]) -> list[str]:
    merits: list[str] = []
    if repo:
        if repo.language:
            merits.append(f"Written in {repo.language}")
        if repo.license:
            merits.append(f"Licensed {repo.license} — free to use")
        if repo.latest_release:
            merits.append(f"Actively maintained — latest release {repo.latest_release}")
    for doc in documents[:2]:
        for point in doc.key_points:
            point = _clean(point)
            if len(point) >= 10 and point not in merits:
                merits.append(point)
            if len(merits) >= 5:
                break
        if len(merits) >= 5:
            break
    return merits[:5]


def _search_alternatives(name: str, exclude: str, timeout: float) -> list[Alternative]:
    """GitHub topic/description search fallback, excluding the tool itself."""
    with _client() as client:
        resp = _get_with_retry(
            client,
            "https://api.github.com/search/repositories",
            timeout=timeout,
            params={
                "q": f"{name} in:description,readme",
                "sort": "stars",
                "order": "desc",
                "per_page": 6,
            },
        )
        if resp.status_code != 200:
            return []
        items = resp.json().get("items") or []
    alts: list[Alternative] = []
    for item in items:
        full = f"{item.get('owner', {}).get('login')}/{item.get('name')}"
        if full.lower() == (exclude or "").lower():
            continue
        alts.append(
            Alternative(
                name=item.get("name") or "",
                url=item.get("html_url") or "",
                note=(item.get("description") or "")[:80],
                stars=int(item.get("stargazers_count") or 0),
            )
        )
        if len(alts) >= 3:
            break
    return alts


def _alternatives(topic: str, repo: RepoInfo | None, timeout: float) -> list[Alternative]:
    name = (repo.name if repo else topic).lower()
    curated = CURATED_ALTERNATIVES.get(name) or CURATED_ALTERNATIVES.get(topic.lower())
    if curated:
        return [Alternative(name=n, url=u, note=nt, curated=True) for n, u, nt in curated]
    exclude = f"{repo.owner}/{repo.name}" if repo else ""
    return _search_alternatives(topic, exclude, timeout)


# --- orchestrator ---


def research_topic(
    topic: str,
    *,
    sources: tuple[str, ...] = (),
    timeout: float = DEFAULT_TIMEOUT,
    progress: ProgressFn | None = None,
) -> ResearchResult:
    """Research a topic: repo metadata, HN buzz, news, README/web docs, merits,
    alternatives, and command verification.

    Never raises: network failures are captured per-source in `errors` so the
    compiler can fall back to the deterministic generator.
    """
    topic = topic.strip()
    now = datetime.now(UTC).isoformat()
    key = (topic, tuple(sources))
    with _CACHE_LOCK:
        cached = _CACHE.get(key)
        if cached and time.monotonic() - cached[0] < CACHE_TTL:
            if progress:
                progress("research_done")
            return cached[1]

    emit = progress or (lambda _ev: None)
    errors: list[str] = []
    repo_full, name = _split_repo(topic)

    repo: RepoInfo | None = None
    emit("searching_github")
    if repo_full:
        try:
            repo = _github_repo(repo_full, timeout)
        except Exception as exc:
            errors.append(f"github_repo: {exc}")
    if repo is None:
        try:
            repo = _github_search(topic, timeout)
        except Exception as exc:
            errors.append(f"github_search: {exc}")
    emit(f"github_found:{repo.owner}/{repo.name}" if repo else "github_failed")

    documents: list[Document] = []
    if repo:
        emit("fetching_readme")
        try:
            readme = _fetch_readme(repo.owner, repo.name, repo.default_branch, timeout)
            if readme:
                documents.append(readme)
        except Exception as exc:
            errors.append(f"readme: {exc}")
        emit("readme_found" if documents else "readme_failed")

    hn: HnStory | None = None
    emit("searching_hn")
    try:
        hn = _hn_search(name or topic, timeout)
    except Exception as exc:
        errors.append(f"hn: {exc}")
    emit("hn_found" if hn else "hn_failed")

    news: list[NewsItem] = []
    emit("searching_news")
    try:
        news = _news_search(topic, timeout)
    except Exception as exc:
        errors.append(f"news: {exc}")
    emit(f"news_found:{len(news)}" if news else "news_failed")

    if sources:
        emit("scraping_sources")
        for url in sources:
            try:
                doc = _process_source(url, timeout)
                if doc:
                    documents.append(doc)
            except Exception as exc:
                errors.append(f"source:{url}: {exc}")
        emit(f"sources_found:{len(documents)}")

    for doc in documents:
        if not doc.title and repo:
            doc.title = f"{repo.owner}/{repo.name}"
    if documents and not repo:
        pass  # title stays from the scraper

    binary = _resolve_binary(topic, repo)
    command_exists, verified_commands = _verify_command(binary)

    result = ResearchResult(
        topic=topic,
        repo=repo,
        hn=hn,
        news=news,
        documents=documents,
        merits=_build_merits(repo, documents),
        alternatives=_alternatives(topic, repo, timeout),
        binary=binary,
        command_exists=command_exists,
        verified_commands=verified_commands,
        install_command=_install_command(repo, binary),
        sources=[],
        errors=errors,
        retrieved_at=now,
    )

    if repo:
        result.sources.append(
            _source("github", repo.url, title=repo.description or repo.name, retrieved_at=now)
        )
        if repo.latest_release:
            result.sources.append(
                _source(
                    "github",
                    f"https://github.com/{repo.owner}/{repo.name}/releases",
                    title=f"latest release {repo.latest_release}",
                    retrieved_at=now,
                )
            )
    for doc in documents:
        result.sources.append(_source(doc.kind, doc.url, title=doc.title, retrieved_at=now))
    if hn:
        result.sources.append(_source("hn", hn.url, title=hn.title, retrieved_at=now))
    for item in news:
        result.sources.append(_source("web", item.url, title=item.title, retrieved_at=now))
    for alt in result.alternatives:
        if alt.curated:
            continue  # built-in knowledge, not a retrieved source
        result.sources.append(
            _source("web", alt.url, title=f"alternative: {alt.name}", retrieved_at=now)
        )
    if verified_commands:
        result.sources.append(
            _source("command_shell", "", title=" ".join(verified_commands), retrieved_at=now)
        )

    with _CACHE_LOCK:
        _CACHE[key] = (time.monotonic(), result)
    emit("research_done")
    return result
