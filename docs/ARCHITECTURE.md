# Kinetiq Architecture

This document describes the high-level architecture of Kinetiq: the modular monolith,
the worker model, the provider abstractions, data flow, and infrastructure — all local,
no Docker.

## 1. Topology

```
                    ┌──────────────┐
                    │  Next.js app │   apps/web   (creative-IDE dashboard)
                    └──────┬───────┘
                           │ REST/JSON
                    ┌──────▼───────┐
                    │   FastAPI    │   apps/api   (orchestration + HTTP API)
                    └──────┬───────┘
                           │
            ┌──────────────┼──────────────┐
            ▼              ▼              ▼
       PostgreSQL       Redis        MinIO (S3)
       (17 + pgvector)  (queue:      (assets, MP4s,
                         BullMQ)      thumbnails)
            │              │              │
            │              ▼              │
            │         Job Queue          │
            │     ┌────────┴────────┐     │
            │     ▼                 ▼     │
            │  AI Worker       Media Worker
            │  (python)         (typescript)
            │  ├ LLM router     ├ VHS
            │  ├ research       ├ Playwright
            │  └ QA/semantic    ├ Remotion
            │                   └ FFmpeg
            │                        │
            └────────────────────────┼───► 9:16 MP4
                                     ▼
                            Publishing connectors
                                     │
                        YouTube / Instagram / TikTok
                                     ▼
                               Analytics brain ──► next content
```

Everything runs as local processes. Postgres, Redis, and MinIO are Homebrew services;
workers are long-running processes started by `scripts/dev.sh` or the Makefile.

## 2. Compiler pipeline (data flow)

```
topic
  → content-brain      (discovery + scoring)        [ai-worker]
  → research           (fact packs w/ provenance)   [ai-worker]
  → script-engine      (formats + acting dirs)      [ai-worker]
  → storyboard         (shots, cadence)             [ai-worker]
  → Content IR         (JSON contract, versioned)   [kinetiq-sdk / content-ir]
  → visual engines     (VHS tape, Playwright shots, Remotion)  [media-worker]
  → voice              (Kokoro/Miso)                [ai-worker]
  → captions           (word-timed)                 [ai-worker]
  → render             (Remotion + FFmpeg)          [media-worker]
  → QA                 (technical + semantic)       [both]
  → human review       (dashboard)                  [web]
  → publish            (connectors)                 [api / worker]
  → analytics          (ingest + fitness)           [ai-worker]
  → feedback           (learning → content-brain)   [ai-worker]
```

## 3. Modules

### 3.1 Python packages (`packages/py`, uv workspace)

| Package | Responsibility | Depends on |
|---|---|---|
| `kinetiq-sdk` | Core models, Content IR types, settings, crypto helpers | — |
| `content-brain` | Topic discovery + scoring formula | sdk, research |
| `research` | Fact packs, provenance, command verification | sdk |
| `script-engine` | Formats, acting directions, IR compilation | sdk, research |
| `storyboard` | Shot planning | sdk |
| `qa-engine` | Technical + semantic QA | sdk |
| `publisher` | Connectors + capability matrix, encrypted tokens | sdk |
| `analytics` | Ingest, fitness score, learnings | sdk |

### 3.2 TypeScript packages (`packages/ts`, bun workspace)

| Package | Responsibility |
|---|---|
| `content-ir` | Zod schemas + validators for Content IR (the contract) |
| `motion-engine` | Remotion components (`<Hook/>`, `<Terminal/>`, …) + composition |
| `caption-engine` | Word-timed kinetic caption timeline + rendering |
| `thumbnail-engine` | Deterministic thumbnail renderer |
| `brand` | BrandProfile types + platform render profiles |

### 3.3 Apps

- **apps/web** — Next.js dashboard. Screens: Home/editorial radar, Idea board, Research,
  Script, Review timeline, Calendar, Settings.
- **apps/api** — FastAPI. Owns HTTP surface, auth, job dispatch, webhooks from platform
  connectors, and serves render status to the dashboard.

### 3.4 Workers

- **workers/ai-worker** (Python) — LLM routing, research, scripting, QA-semantic, TTS
  (Kokoro/Miso), STT (faster-whisper), analytics learning. Consumes BullMQ jobs.
- **workers/media-worker** (TypeScript) — VHS tape compilation, Playwright shots, Remotion
  render, FFmpeg normalization. Consumes BullMQ jobs.

## 4. Provider abstractions

Both are interface-first so providers are swappable and routing is policy-driven.

### 4.1 LLMProvider

```
route(task) → primary = local (Ollama, small model)
              fallback = Groq (fast) → Gemini (quality) → OpenRouter (breadth)
```

Router policy: if `LLM_LOCAL_BASE_URL` is reachable, use it for cheap/high-volume tasks
(e.g., scoring, classification). For reasoning-heavy or multimodal tasks, route to the
best configured free tier. 429s degrade down the chain. See `docs/FREE-TIER.md`.

### 4.2 VoiceProvider

```
route(voice_quality) → "auto"      = kokoro (local, offline)
                       "human"     = miso (hosted API / cloud GPU)
                       "premium"   = fish | elevenlabs
```

Acting directions (`energy`, `pause_after`, `emphasis`) are translated per provider;
unsupported controls degrade gracefully (documented).

## 5. Data model (core tables)

`workspaces`, `brands`, `channels`, `topics`, `content_ideas`, `research` (fact packs),
`scripts`, `storyboards`, `assets`, `renders`, `publications`, `analytics`, `learnings`,
`jobs`, `tokens` (encrypted).

Key relation: `idea → research → script → storyboard → render → publication → analytics
→ learning`, with foreign keys preserved along the chain for full provenance.

## 6. Queue & jobs

- **Redis + BullMQ.** Job types: `research`, `script`, `storyboard`, `terminal_capture`,
  `browser_capture`, `voice`, `captions`, `render`, `qa`, `publish`, `analytics_ingest`,
  `learning`.
- Jobs carry `content_id` and a `job_version`; failed jobs retry with backoff and can be
  manually re-queued from the dashboard.
- Long-running workflows are simple state machines today; if they grow failure-prone,
  we evaluate Temporal (explicitly deferred — do not adopt early).

## 7. Storage

- **Assets:** MinIO (S3 API). Buckets: `kinetiq-media` (videos), `kinetiq-assets`
  (fonts, logos, fixtures), `kinetiq-renders`.
- **Metadata:** Postgres. **Embeddings:** pgvector column for semantic search across
  topics/scripts/learnings.
- **Cache:** Redis (rate-limit bookkeeping, session cache, short-lived research cache).

## 8. Observability

- **OpenTelemetry** SDK in API + workers, exporting to a local collector.
- **Prometheus** scrapes metrics (job durations, provider success rates, render times).
- **Grafana + Loki** for dashboards and logs.
- All local via Homebrew; optional in dev (toggled by `OTEL_*` env vars).

## 9. Deployment (beyond local)

No Kubernetes on day one. When Kinetiq moves to a server: one box + workers (Docker or
systemd), MinIO → S3-compatible, same BullMQ model. Keep local and server on the same
provider abstraction so portability stays free.

## 10. Evolution path

1. **v0.1** — compiler only: `topic.json → MP4`.
2. **v0.2** — content brain + voice + captions.
3. **v1.0** — dashboard, publishing, analytics loop.
4. **v2.0+** — multi-brand SaaS (tech / AI / education creators) reusing the same IR
   pipeline behind `BrandProfile` boundaries.