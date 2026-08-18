<div align="center">

# ⚡ Kinetiq

### An AI-native technical media engine

*Research once. Demonstrate automatically. Explain beautifully. Publish everywhere. Learn from the audience.*

[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![PRs Welcome](https://img.shields.io/badge/PRs-welcome-brightgreen.svg)](CONTRIBUTING.md)
[![Built with mise](https://img.shields.io/badge/built%20with-mise-8A2BE2)](.mise.toml)
[![Conventional Commits](https://img.shields.io/badge/Conventional%20Commits-1.0.0-yellow.svg)](CONTRIBUTING.md#commit-conventions)

</div>

---

Kinetiq turns a single idea into a complete, branded technical short — automatically.

> `"Make a 35-second reel about fzf for Linux developers."`
>
> → research → fact-packed script → scripted terminal demo → voice → kinetic captions
> → motion graphics → rendered 9:16 MP4 → QA → publish → analytics → **smarter next video**

It is **not** an "AI video generator #847." It is a **compiler**: AI produces a structured
intermediate representation (Content IR), and deterministic renderers turn that IR into
video. Facts carry provenance. The output carries a consistent visual grammar. Analytics
close the loop so the machine learns what to make next.

---

## Why it's different

| | Typical AI video generator | Kinetiq |
|---|---|---|
| Core | Prompt → slop video | Research → **Content IR** → deterministic renderers |
| Facts | "Trust me" | **Provenance-backed fact packs** |
| Terminal demo | Fake stock footage | **VHS scripted** — real commands, deterministic |
| Visuals | Random every time | One **brand grammar** across every video |
| Voice | Random AI voice | One **canonical narrator** (Kokoro local / Miso "real human") |
| Learning | Nothing | **Analytics brain** feeds the next content cycle |

---

## The pipeline

```
topic ─► research ─► score ─► script ─► Content IR ─┬─► VHS (terminal) ─┐
                                                     ├─► Playwright (browser) ─┤
                                                     ├─► Kokoro/Miso (voice) ─┤
                                                     ├─► faster-whisper (captions) ─┤
                                                     └─► Remotion (motion) ─┘
                                                        │
                                                        ▼
                                              FFmpeg normalize ─► 9:16 MP4
                                                        │
                                        technical + semantic QA ─► review
                                                        │
                                              publish ─► analytics ─► next idea
```

Full architecture: [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) ·
Content IR spec: [docs/IR-SPEC.md](docs/IR-SPEC.md)

---

## Quick start (local, no Docker)

Requires macOS/Linux, [mise](https://mise.jdx.dev) and [Homebrew](https://brew.sh).

```bash
brew install mise
eval "$(mise activate zsh)"     # add to ~/.zshrc
git clone https://github.com/your-org/kinetiq.git && cd kinetiq
make setup                       # toolchain + services + deps + db + seed
make dev                         # API + dashboard + workers
```

That's it. `make setup` is idempotent and safe to re-run. Detailed steps, GUI
alternatives (DBngin), and manual setup: [docs/INSTALLATION.md](docs/INSTALLATION.md).

## Tech stack

| Layer | Choice |
|---|---|
| Toolchain | [mise](https://mise.jdx.dev) — runtimes, tasks, env in one file |
| Dashboard | Next.js 15 · React 19 · TypeScript · Tailwind v4 · shadcn/ui |
| API | FastAPI · Python 3.14 |
| Package mgrs | bun (TS) · uv (Python) |
| Lint/format | Biome · ruff + mypy |
| DB / cache / storage | PostgreSQL 17 (+pgvector) · Redis 7 · MinIO — **all local** |
| Terminal capture | VHS (+ ttyd + FFmpeg) |
| Browser capture | Playwright |
| Video | Remotion · FFmpeg 8 |
| **LLM** | Ollama (local) → Groq / Gemini / OpenRouter free tiers — hybrid router |
| **Voice** | Kokoro-82M (local, offline) → Miso TTS 8B ("real human") → optional premium |
| **STT** | faster-whisper · Groq `whisper-large-v3` |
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

| Phase | Deliverable |
|---|---|
| 0 | Brand + visual grammar + voice persona |
| **1** | **Video compiler: JSON → VHS → Remotion → MP4** *(north star)* |
| 2 | Content Brain: research, fact packs, scoring, script formats |
| 3 | Voice + word-timed kinetic captions |
| 4 | Browser automation (Playwright cinematic shots) |
| 5 | Dashboard (ideas, scripts, review timeline, calendar) |
| 6 | Publishing connectors (YouTube → Instagram → TikTok) |
| 7 | Analytics brain + content fitness |
| 8 | Autonomous editorial engine |

We build the **video compiler first** — one command producing a genuinely excellent
technical reel before we touch the dashboard or OAuth. Details in
[docs/PRD.md](docs/PRD.md).

## Contributing

We welcome contributors. Start with [CONTRIBUTING.md](CONTRIBUTING.md). Please read our
[Code of Conduct](CODE_OF_CONDUCT.md) and check `good first issue` labels. PRs are
preferred over issues for concrete changes.

## Security

Report vulnerabilities privately — see [SECURITY.md](SECURITY.md). API keys are encrypted
at rest; never commit `.env`.

## License

MIT — see [LICENSE](LICENSE). Copyright © 2026 Kinetiq Contributors.