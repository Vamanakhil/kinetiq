<div align="center">

<img src="assets/banner.svg" alt="Kinetiq — an AI-native technical media engine" width="100%">

[![CI](https://github.com/vamanakhil/kinetiq/actions/workflows/ci.yml/badge.svg)](.github/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![PRs Welcome](https://img.shields.io/badge/PRs-welcome-brightgreen.svg)](CONTRIBUTING.md)
[![Built with mise](https://img.shields.io/badge/built%20with-mise-8A2BE2)](.mise.toml)
[![Conventional Commits](https://img.shields.io/badge/Conventional%20Commits-1.0.0-yellow.svg)](CONTRIBUTING.md#commit-conventions)

</div>

---

Kinetiq turns a single idea into a complete, branded technical short — automatically.

> `"Make a 35-second reel about fzf for Linux developers."`
>
> → live research → fact-packed script → animated terminal demo → narration
> → rendered 9:16 4K MP4 → QA report → captions → thumbnail

It is **not** an "AI video generator #847." It is a **compiler**: content becomes a
structured intermediate representation (Content IR), and deterministic renderers turn
that IR into video. Facts carry provenance. The output carries a consistent visual
grammar.

---

## Status — what works today

The **Phase 1 video compiler is functional end-to-end**, fully offline-capable:

- **Live research engine** — GitHub repo metadata, Hacker News buzz, news headlines,
  on-machine command verification (`ripgrep`→`rg` resolved and `--help`-checked), plus
  user-supplied sources. Every claim lands in a provenance-backed `factpack.json`.
- **Deterministic script engine** — four formats (`terminal_trick`, `open_source_radar`,
  `under_the_hood`, `build_log`) with influencer-style narration, merits, alternatives,
  and CTAs. No LLM keys required.
- **4K renderer** — `2160×3840@24` vertical video: template cover card, stat/project
  cards, bullet cards, and an **animated typewriter terminal** that types real commands
  and shows real captured output at readable pace.
- **Voice + captions + QA** — macOS `say` narration (Indian English voice by default),
  SRT captions, thumbnail, and a technical QA gate (resolution, fps, codec, audio,
  black frames, caption safety).

Planned next: Remotion motion graphics, Playwright browser shots, publishing
connectors, analytics loop — see [Roadmap](#roadmap).

---

## Why it's different

| | Typical AI video generator | Kinetiq |
|---|---|---|
| Core | Prompt → slop video | Research → **Content IR** → deterministic renderers |
| Facts | "Trust me" | **Provenance-backed fact packs** |
| Terminal demo | Fake stock footage | **Real commands, real output**, deterministically replayed |
| Visuals | Random every time | One **brand grammar** across every video |
| Voice | Random AI voice | One **canonical narrator** per brand |
| Learning | Nothing | **Analytics brain** feeds the next content cycle *(planned)* |

---

## The pipeline

```
topic ─► research ─► script ─► Content IR ─┬─► animated terminal (Pillow+FFmpeg) ─┐
                                            ├─► brand cards (Pillow) ──────────────┤
                                            ├─► macOS say / Kokoro (voice) ────────┤
                                            └─► caption engine (SRT) ──────────────┘
                                                       │
                                                       ▼
                                             FFmpeg assemble ─► 2160×3840 MP4
                                                       │
                                             technical QA ─► report.json
```

Full architecture: [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) ·
Content IR spec: [docs/IR-SPEC.md](docs/IR-SPEC.md)

---

## Quick start

Two prerequisites only: **mise** (toolchain manager) and **FFmpeg** is pulled in by
mise automatically. Works on macOS and Linux.

**1 — Install mise**

```bash
# macOS
brew install mise
echo 'eval "$(mise activate zsh)"' >> ~/.zshrc && exec zsh

# Linux (Debian/Ubuntu/Fedora/arch — one-liner)
curl https://mise.run | sh
echo 'eval "$(~/.local/bin/mise activate zsh)"' >> ~/.zshrc && exec zsh
```

**2 — Clone, setup, run**

```bash
git clone https://github.com/Vamanakhil/kinetiq.git && cd kinetiq
make setup          # toolchain + deps + .env  (~2 min, zero API keys)
make compile        # proof: renders a test video fully offline
make dev            # API :8001 + dashboard :3100 + workers
```

**3 — Compile your first video**

Open **http://localhost:3100/compile**, type a topic (try `zoxide`), pick a format,
hit compile. Or straight from the CLI:

```bash
uv run kt-compile ripgrep --format open_source_radar --duration 30 --out output
```

> **Linux note:** narration uses `espeak-ng` (`sudo apt install espeak-ng`) or any
> macOS `say`. Postgres/Redis/MinIO are **not required** to compile — they power the
> optional full platform stack (`make setup --with-services` on macOS).

Detailed steps: [docs/INSTALLATION.md](docs/INSTALLATION.md).

## Tech stack

| Layer | Choice |
|---|---|
| Toolchain | [mise](https://mise.jdx.dev) — runtimes, tasks, env in one file |
| Dashboard | Next.js 15 · React 19 · TypeScript · Tailwind v4 · shadcn/ui |
| API | FastAPI · Python 3.14 |
| Package mgrs | bun (TS) · uv (Python) |
| Lint/format | Biome · ruff + mypy |
| DB / cache / storage *(optional)* | PostgreSQL 17 (+pgvector) · Redis 7 · MinIO — not needed for the compiler |
| Terminal demo | Animated typewriter renderer (Pillow + FFmpeg) — real commands, real output |
| Video | FFmpeg 8 (assemble + normalize) · Pillow (cards/frames) |
| **LLM** | Ollama (local) → Groq / Gemini / OpenRouter free tiers — hybrid router *(optional)* |
| **Voice** | macOS `say` (offline default, Indian English) → Kokoro-82M → optional premium |
| **STT** | faster-whisper · Groq `whisper-large-v3` *(planned captions upgrade)* |
| Research | GitHub API · HN Firebase + Algolia · Google News RSS · Reddit — all free |
| Observability | OpenTelemetry · Prometheus · Grafana · Loki |
| CI | GitHub Actions (free) |

Every external API above has a free tier — details and honest caveats in
[docs/FREE-TIER.md](docs/FREE-TIER.md).

## Repository structure

```
apps/            web/  (Next.js dashboard)   api/  (FastAPI backend)
packages/py/     kinetiq-sdk · content-brain · research · script-engine
                 storyboard · qa-engine · publisher · analytics
packages/ts/     content-ir (zod) · motion-engine (Remotion) · caption-engine
                 thumbnail-engine · brand
workers/         media-worker (VHS/Playwright/Remotion/FFmpeg)
                 ai-worker (LLM + research jobs)
infra/local/     Homebrew service manifests + service control
scripts/         setup.sh · services.sh · dev.sh · seed.sh · healthcheck.sh
docs/            PRD · ARCHITECTURE · IR-SPEC · INSTALLATION · FREE-TIER · GLOSSARY
```

## Roadmap

| Phase | Deliverable | Status |
|---|---|---|
| 0 | Brand + visual grammar + voice persona | ✅ |
| **1** | **Video compiler: topic → research → IR → MP4** *(north star)* | ✅ **working** |
| 2 | Content Brain: research, fact packs, scoring, script formats | ✅ core done |
| 3 | Voice + word-timed kinetic captions | 🟡 voice done · kinetic captions next |
| 4 | Browser automation (Playwright cinematic shots) | ⏳ |
| 5 | Dashboard (ideas, scripts, review timeline, calendar) | 🟡 compile page live |
| 6 | Publishing connectors (YouTube → Instagram → TikTok) | ⏳ scaffolded |
| 7 | Analytics brain + content fitness | ⏳ scaffolded |
| 8 | Autonomous editorial engine | ⏳ |

The compiler north star shipped; the next frontier is kinetic captions, cinematic
browser shots, and the publish→analytics loop. Details in [docs/PRD.md](docs/PRD.md).

## Contributing

We welcome contributors. Start with [CONTRIBUTING.md](CONTRIBUTING.md). Please read our
[Code of Conduct](CODE_OF_CONDUCT.md) and check `good first issue` labels. PRs are
preferred over issues for concrete changes.

## Security

Report vulnerabilities privately — see [SECURITY.md](SECURITY.md). API keys are encrypted
at rest; never commit `.env`.

## License

MIT — see [LICENSE](LICENSE). Copyright © 2026 Kinetiq Contributors.