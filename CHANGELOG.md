# Changelog

All notable changes to Kinetiq are documented here. Format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and versioning follows
[Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added

- **Live research UX (R1)** — the compiler now streams granular research events
  (`searching_github`, `github_found:owner/name`, `fetching_readme`, `searching_hn`,
  `searching_news`, `news_found:n`, `scraping_sources`, `sources_found:n`,
  `research_done`) into the job; the dashboard renders them as a live
  "researching across the internet" feed while the job runs.
- **User-supplied sources (R2)** — `POST /api/compile` accepts a `sources` list
  (GitHub repos, articles, websites); each URL is fetched and parsed (README
  extraction for repos, meta/title/paragraph scraping via BeautifulSoup for pages)
  and folded into the script and fact pack. CLI gains `--source URL` (repeatable).
- **Merits + alternatives (R3)** — a curated alternatives map (zoxide, ripgrep, fzf,
  fd, bat, jq, tmux, btop) with a GitHub topic-search fallback, plus merit bullets
  derived from the repo and README. Both render as dedicated section types
  (`merits` / `alternatives`), are narrated by the script engine, and are recorded
  in `factpack.json` with provenance.
- **Standardized format catalog (R4)** — `kt-script-engine.formats` defines the four
  formats with `category` (`demo` / `showcase` / `explainer` / `story`), a tagline,
  and an explicit section structure; exposed via `GET /api/compile/formats`; the
  dashboard renders them as category-labeled tabs fetched live from the API.
- **Duration budgeting (R5)** — `target_duration` is now a real floor + cap: short
  narration is padded so each section lasts at least `target/n` (total hits the
  target exactly), while narration longer than the target wins (never cut off
  mid-sentence). Padded sections get a minimal ambient music bed (filtered brown
  noise + slow tremolo) sidechain-ducked under the voice via `ffmpeg`, so padding
  never sounds like dead air. Terminal-demo clips are now padded to their exact
  section duration (`-stream_loop` + `-t`), fixing sections that rendered ~2s short.
- **Influencer-style scripts (R6)** — the deterministic script engine now writes
  denser, richer narration per section (real stats, verified live demos, merit
  bullets, alternatives, install lines, CTAs) tuned to each format's category.
- **4K rendering (R7)** — all Pillow/ffmpeg output is now rendered at `2160x3840`
  (9:16 vertical, 24 fps, CRF 18) with all card artwork, bullets, and charts scaled
  2×, replacing the previous `1080x1920` canvas.
- **Slow, readable terminal demos (R7)** — terminal sections are now rendered with a
  Pillow animated typewriter (real frames at 24 fps) instead of the VHS binary:
  command types itself (0–20% of the section), output reveals line-by-line
  (20–52%), then holds readable (52–100%) with a blinking cursor. Demo commands are
  allowlisted per tool and are **actually executed** when safe (`uv pip install
  --dry-run`, `echo … | rg quick`, `fd -e py`, `jq`, `tmux list-sessions`,
  `git log --oneline`), falling back to curated transcripts for interactive/stateful
  tools (zoxide, fzf, bat). Fixes the old fast-blur-of-keystrokes terminal.
- **Indian English narration (R7)** — TTS now prefers a native Indian English voice
  (`Rishi`, then `Aman`/`Veena`/`Samantha`) and reads at a slower, clearer 150 WPM.
- **Template cover card (R7)** — every format now opens with a `cover` section
  (new `SectionType` shared across Python + TypeScript IR): Kinetiq wordmark, the
  topic in large uppercase, the format's tagline, and a footer; gives the video a
  deliberate intro instead of jumping straight into the terminal.
- **Live research enrichment** (`kt-research`) — scripts are now fed real, provenanced
  data before rendering: GitHub repo metadata (stars, forks, license, description,
  latest release) via the REST API with exact-name search matching, Hacker News buzz via
  Algolia, news headlines via Google News RSS, and **on-machine command verification**
  (resolves the real binary — `ripgrep`→`rg` — and only claims a live demo when `--help`
  actually exits 0). Enrichment is off by default for nothing: every source fails
  independently, 5xx responses retry up to 3×, results are TTL-cached, and the whole
  stage is optional (`enrich: false` / `--no-enrich`) with graceful offline fallback.
- **Provenance-backed fact packs** — `factpack.json` now records every real claim with
  its `Source` (github / hn / web / command_shell) and `retrieved_at`, instead of the
  deterministic placeholder.
- **Research-driven script content** — narration and visuals use real numbers (spoken
  for TTS, compact like `48.7k` on screen), real repo descriptions, real install lines
  (`cargo install zoxide` vs `brew install`), real URLs, and a "Trending on Hacker News"
  angle when points ≥ 50.
- **Compiler API + UI wiring** — `POST /api/compile` accepts an `enrich` flag; the job
  result exposes the research summary (repo, stars, verified command, HN points, source
  count); the dashboard gained an "Enrich with live data" toggle and a live-research
  panel next to the QA checklist, plus a `factpack.json` download.
- **Working video compiler** (`kt-compiler`) — the Phase 1 north star is now functional
  end-to-end and fully offline: topic → deterministic script → Content IR → rendered
  `2160x3840@24` MP4 with narration, SRT captions, thumbnail, fact pack, and QA report.
- **Deterministic script engine** — topic + format → narration + visuals with voice-driven
  timing (sections last exactly as long as their narration) and no LLM API keys required.
- **Real terminal demos** — VHS (installed binary) + ttyd render genuine terminal
  animation; all other sections (stat / project card / browser shot / diagram / callout /
  CTA / explanation / merits / alternatives) render as brand-consistent Pillow cards.
- **Zero-dependency TTS** — macOS `say` → ffmpeg WAV synthesis for voice (works on any
  Mac with no installs); kokoro-onnx slots in as the higher-quality backend when present.
- **Compiler API** — `POST /api/compile` runs the pipeline in the background with
  stage-by-stage progress; `GET /api/compile/{id}` polls status; rendered artifacts are
  served statically under `/output`; CORS enabled for the dashboard.
- **Compiler UI** — `/compile` page in the Next.js dashboard: pick a topic/format/duration,
  watch the job run, play the rendered video, download captions/report, and see technical
  QA results.
- **`py.typed` markers** — all eight Python packages now ship type markers so `mypy`
  type-checks the full workspace under strict mode.

### Changed

- `kt-research` is now a real research engine (was model-only); GitHub/HN/news sources
  from `docs/FREE-TIER.md` are implemented, keyless, and degrade gracefully offline.
- API dev port defaults to `8001` and web dev to `3100` (avoid clashing with other local
  projects on `8000`/`3000`); overridable via `API_PORT`/`WEB_PORT`.
- `scripts/seed.sh` defines its previously-missing `warn()` helper.
- `qa-engine` duration check accepts a `min_duration` so short-form demos validate
  honestly.
- Working project name promoted from internal codename *FORGE* to **Kinetiq**.
- vhs/ttyd are now installed as real binaries (`~/.local/bin/vhs` + Homebrew ttyd) rather
  than mise-managed tools that the registry could not resolve.
- Terminal-demo rendering moved from the VHS binary to an in-process Pillow animated
  typewriter (deterministic, no external runtime, real frame pacing) at 2160x3840.

### Fixed

- Terminal demos previously flashed through keystrokes far too fast to read; the new
  Pillow typewriter types at a readable pace, pauses while output is revealed, and holds
  the final screen so viewers can actually follow the command.
- `_capture_output` ran commands through `shlex.split`, which mangled piped commands
  (`echo '…' | rg quick` printed the whole command line as output); it now runs through
  the shell so pipes behave and real output is captured.

- Terminal-demo clips rendered ~2s shorter than their section duration (VHS
  captures shorter than the target; `-t` only trimmed, never padded). They are now
  padded to the exact duration with `-stream_loop` + `-t`.
- README parsing pulled link-target noise and generic headings (e.g. "CHANGELOG")
  into merit bullets; the parser now keeps only the visible link text, drops generic
  section headings, prefers bullet points, and falls back to the repo name for the
  title.
- Curated alternatives were counted as network-retrieved `sources`, breaking offline
  degradation guarantees; they are now flagged `curated` and excluded from `sources`
  (they remain available to the script engine as built-in knowledge).

### Removed

- Docker Compose; all infrastructure now runs as native local processes.