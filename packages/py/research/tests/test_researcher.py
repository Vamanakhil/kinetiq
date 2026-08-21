"""Tests for kt_research.researcher — mocked network, verified command resolution."""

from __future__ import annotations

from typing import Any

import pytest
from kt_research import research_topic
from kt_research.researcher import _CACHE, KNOWN_BINARIES


class FakeResponse:
    def __init__(
        self,
        status_code: int,
        *,
        json: dict[str, Any] | None = None,
        text: str = "",
        exc: Exception | None = None,
    ):
        self.status_code = status_code
        self._json = json
        self.text = text
        self.exc = exc

    def json(self) -> dict[str, Any]:
        if self._json is None:
            raise ValueError("no json body")
        return self._json


class FakeClient:
    """In-memory httpx.Client substitute keyed on URL fragments."""

    def __init__(self, routes: dict[str, FakeResponse]):
        self.routes = routes
        self.calls: list[str] = []

    def __enter__(self) -> FakeClient:
        return self

    def __exit__(self, *_: object) -> None:
        return None

    def get(
        self, url: str, *, timeout: float | None = None, params: dict[str, Any] | None = None
    ) -> FakeResponse:
        self.calls.append(url)
        for frag, resp in self.routes.items():
            if frag in url:
                if resp.exc is not None:
                    raise resp.exc
                return resp
        return FakeResponse(404)


def _repo_route() -> dict[str, FakeResponse]:
    repo = {
        "name": "ripgrep",
        "full_name": "BurntSushi/ripgrep",
        "html_url": "https://github.com/BurntSushi/ripgrep",
        "description": "A fast alternative to grep",
        "language": "Rust",
        "license": {"spdx_id": "MIT"},
        "stargazers_count": 67400,
        "forks_count": 3100,
        "open_issues_count": 90,
        "archived": False,
        "default_branch": "master",
        "owner": {"login": "BurntSushi"},
        "created_at": "2016-03-12T00:00:00Z",
        "pushed_at": "2026-08-01T00:00:00Z",
    }
    return {
        "releases/latest": FakeResponse(200, json={"tag_name": "14.1.1"}),
        "api.github.com/repos/": FakeResponse(200, json=repo),
        "hn.algolia.com": FakeResponse(
            200,
            json={
                "hits": [
                    {
                        "objectID": "1",
                        "title": "ripgrep 14 released",
                        "url": "https://example.com/rg",
                        "points": 320,
                        "author": "alice",
                        "created_at": "2026-08-10T00:00:00Z",
                    }
                ]
            },
        ),
        "news.google.com": FakeResponse(
            200,
            text=(
                "<?xml version='1.0'?><rss><channel><item>"
                "<title>Ripgrep makes search fast - TechDaily</title>"
                "<link>https://example.com/story</link>"
                "<pubDate>Mon, 11 Aug 2026 00:00:00 GMT</pubDate>"
                "</item></channel></rss>"
            ),
        ),
    }


@pytest.fixture(autouse=True)
def _clear_cache() -> None:
    _CACHE.clear()


@pytest.fixture
def fake_github(monkeypatch: pytest.MonkeyPatch) -> FakeClient:
    client = FakeClient(_repo_route())
    monkeypatch.setattr("kt_research.researcher.httpx.Client", lambda *a, **k: client)
    monkeypatch.setattr("kt_research.researcher.shutil.which", lambda _: "/usr/local/bin/rg")
    monkeypatch.setattr(
        "kt_research.researcher.subprocess.run",
        lambda *a, **k: type("R", (), {"returncode": 0})(),
    )
    return client


def test_research_full_enrichment(fake_github: FakeClient) -> None:
    r = research_topic("BurntSushi/ripgrep")
    assert r.repo is not None
    assert r.repo.stars == 67400
    assert r.repo.name == "ripgrep"
    assert r.repo.language == "Rust"
    assert r.repo.license == "MIT"
    assert r.repo.latest_release == "14.1.1"
    assert r.hn is not None and r.hn.points == 320
    assert len(r.news) == 1
    assert r.binary == "rg"  # KNOWN_BINARIES mapping
    assert r.command_exists is True
    assert r.verified_commands == ["rg --help"]
    assert len(r.sources) >= 4
    assert r.errors == []


def test_binary_mapping_known_binaries() -> None:
    assert KNOWN_BINARIES["ripgrep"] == "rg"


def test_github_search_fallback(monkeypatch: pytest.MonkeyPatch) -> None:
    repo = {
        "name": "fzf",
        "html_url": "https://github.com/junegunn/fzf",
        "description": "command-line fuzzy finder",
        "language": "Go",
        "license": {"spdx_id": "MIT"},
        "stargazers_count": 61000,
        "forks_count": 2300,
        "open_issues_count": 0,
        "owner": {"login": "junegunn"},
        "created_at": "",
        "pushed_at": "",
        "archived": False,
        "default_branch": "master",
    }
    client = FakeClient(
        {
            "api.github.com/search/repositories": FakeResponse(200, json={"items": [repo]}),
            "hn.algolia.com": FakeResponse(404),
            "news.google.com": FakeResponse(404),
        }
    )
    monkeypatch.setattr("kt_research.researcher.httpx.Client", lambda *a, **k: client)
    monkeypatch.setattr("kt_research.researcher.shutil.which", lambda _: None)

    r = research_topic("fzf")
    assert r.repo is not None and r.repo.name == "fzf"
    assert r.hn is None
    assert r.command_exists is False
    assert r.verified_commands == []
    assert any("search/repositories" in c for c in client.calls)
    assert len(r.sources) == 1  # the github hit; fzf's alternatives are curated
    assert r.alternatives and all(a.curated for a in r.alternatives)


def test_search_prefers_exact_name_match(monkeypatch: pytest.MonkeyPatch) -> None:
    """Search for 'tmux' must not resolve to an unrelated top-starred repo."""
    unrelated = {
        "name": "fzf",
        "html_url": "https://github.com/junegunn/fzf",
        "description": "fuzzy finder",
        "language": "Go",
        "stargazers_count": 90000,
        "forks_count": 1,
        "owner": {"login": "junegunn"},
        "archived": False,
        "default_branch": "master",
    }
    exact = {
        "name": "tmux",
        "html_url": "https://github.com/tmux/tmux",
        "description": "terminal multiplexer",
        "language": "C",
        "license": {"spdx_id": "ISC"},
        "stargazers_count": 37000,
        "forks_count": 2100,
        "owner": {"login": "tmux"},
        "archived": False,
        "default_branch": "master",
    }
    client = FakeClient(
        {
            "api.github.com/search/repositories": FakeResponse(
                200, json={"items": [unrelated, exact]}
            ),
            "hn.algolia.com": FakeResponse(404),
            "news.google.com": FakeResponse(404),
        }
    )
    monkeypatch.setattr("kt_research.researcher.httpx.Client", lambda *a, **k: client)
    monkeypatch.setattr("kt_research.researcher.shutil.which", lambda _: None)

    r = research_topic("tmux")
    assert r.repo is not None
    assert r.repo.name == "tmux"  # exact-name match wins over the 90k-star fzf
    assert r.repo.owner == "tmux"


def test_graceful_degradation_offline(monkeypatch: pytest.MonkeyPatch) -> None:
    client = FakeClient(
        {
            "api.github.com/repos/": FakeResponse(500, exc=ConnectionError("offline")),
            "api.github.com/search/repositories": FakeResponse(500, exc=ConnectionError("offline")),
            "hn.algolia.com": FakeResponse(500, exc=ConnectionError("offline")),
            "news.google.com": FakeResponse(500, exc=ConnectionError("offline")),
        }
    )
    monkeypatch.setattr("kt_research.researcher.httpx.Client", lambda *a, **k: client)
    monkeypatch.setattr("kt_research.researcher.shutil.which", lambda _: None)

    r = research_topic("zoxide")
    assert r.repo is None
    assert r.sources == []
    assert r.alternatives  # curated alternatives survive offline (built-in knowledge)
    assert all(a.curated for a in r.alternatives)
    assert len(r.errors) >= 3  # github, hn, news all reported, never raised


def test_result_is_cached(fake_github: FakeClient) -> None:
    first = research_topic("BurntSushi/ripgrep")
    second = research_topic("BurntSushi/ripgrep")
    assert first is second  # same object from the TTL cache
    assert len(fake_github.calls) == 6  # repo + releases + README(2) + hn + news
