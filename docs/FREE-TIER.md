# Free-Tier Registry

Every external service Kinetiq uses, with free limits, the catch, and license caveats.
**This is a living document — update it whenever a provider or policy changes.** The
defaults are chosen so the pipeline works with **zero API keys**.

Legend: ✅ free/permanent tier · ⚠️ caveat · 🔒 commercial restriction

## LLM (LLMProvider)

| Provider | Model(s) | Free limits | Catch | Status |
|---|---|---|---|---|
| **Ollama (local)** | any (e.g. qwen3:4b) | unlimited, private | CPU-bound; small models only on 8 GB machines | ✅ default |
| **Groq** | llama-3.3-70b-versatile, gpt-oss-120b, qwen3-32b | ~14k req/day; 6k TPM on small models | 429s on TPM; model list can change | ✅ fallback (fast) |
| **Google AI Studio (Gemini)** | gemini-2.5-flash | generous daily; 1M context | "free" is per-model; quota-zero on some | ✅ fallback (quality) |
| **OpenRouter** | `:free` models | rate-limited | free models vanish without notice; check list | ✅ breadth |
| **Cerebras / Mistral / GitHub Models / Cloudflare Workers AI** | open-weights mix | free tiers | volatile catalogs; per-model caveats | ⚠️ optional |
| **Hugging Face Inference** | thousands | ~1k req/day | cold starts 30 s+; not for prod | ⚠️ experiments |

**Routing policy:** local first for cheap tasks → Groq for fast → Gemini for quality →
OpenRouter for breadth. 429s degrade down the chain. Never single-provider.

## Voice / TTS (VoiceProvider)

| Provider | Quality | Free/limits | License / commercial | Status |
|---|---|---|---|---|
| **Kokoro-82M** (local) | good narration | unlimited, CPU, 54 voices | Apache-2.0 — commercial ✅ | ✅ default |
| **Miso TTS 8B** (hosted/cloud GPU) | "real human", emotive, 1-shot clone | cheap API (~$0.005/char ≈ $0.10/reel); open weights | modified MIT — commercial ✅ | ⭐ human tier |
| **Fish Speech S2/S2 Pro** | benchmark SOTA | free tier ~7 min/mo | **weights NON-commercial** 🔒 (paid license/API required) | ⚠️ premium only |
| **Chatterbox** (MIT) | near-ElevenLabs, cloning | needs ~4–6 GB VRAM | MIT — commercial ✅ | ⚠️ optional |
| **Qwen3-TTS** | multilingual, emotion | local | Apache-2.0 ✅ | ⚠️ optional |
| **ElevenLabs** | premium | trial credits | paid | 🔒 premium |

**Voice routing:** `auto` → Kokoro (local, offline). `human` → Miso (hosted API). `premium`
→ Fish paid API or ElevenLabs.

## STT (captions)

| Provider | Model | Free limits | Catch | Status |
|---|---|---|---|---|
| **faster-whisper** (local) | base/small | unlimited | slower on CPU; needs a bit of RAM | ✅ default |
| **Groq** | whisper-large-v3 | within free tier | same TPM limits as LLM | ✅ fallback |

## Research data

| Source | Free limits | Notes |
|---|---|---|
| **GitHub REST API** | 60 req/hr anonymous; 5,000/hr with token | implemented — get a free fine-grained token → `GITHUB_TOKEN` |
| **HN Firebase API** | keyless, real-time | `/v0/topstories.json`, item lookups |
| **Algolia HN Search** | keyless | implemented — used for per-topic story/points lookup |
| **Google News RSS** | keyless | implemented — top 3 headlines per topic |
| **Reddit JSON** | keyless | `.json` endpoints for r/programming etc. (not yet wired) |

> The `kt-research` engine currently implements GitHub (repo + search with exact-name
> matching + latest release + README fetch), Algolia HN, Google News RSS, user-supplied
> source scraping (README / article / website), on-machine command verification, merit
> bullets, and alternatives (curated map + GitHub topic-search fallback). Each source
> fails independently with retries on 5xx; results are cached 60 s in-process. GitHub
> anonymous search is 10 req/min — the retries in `_get_with_retry` stay well within it.

## Media & platform

| Service | Free/limits | Notes |
|---|---|---|
| **VHS + ttyd + FFmpeg** | open source, unlimited | local, deterministic |
| **Playwright** | open source | local browser capture |
| **Remotion** | open source | React video rendering |
| **Google Fonts / Lucide** | free | brand fonts + icons |
| **PostgreSQL + pgvector / Redis / MinIO** | open source | local via Homebrew |
| **GitHub Actions** | free for public repos | CI + release-drafter |
| **YouTube Data API** | 10k units/day | ⚠️ unverified uploads are **private-only** until API audit |

## Publishing connectors (capability matrix)

| Platform | Upload | Schedule | Draft | Analytics | Gate |
|---|---|---|---|---|---|
| YouTube | ✅ | ✅ | — | ✅ | API audit → private-only until approved |
| Instagram (Reels) | ✅ | via container | ✅ | ✅ | Professional account required |
| TikTok | ✅ | upload-to-draft | ✅ | partial | audit / authz; branding cautions |

> **Branding caution:** TikTok's developer guidelines caution against adding
> logos/watermarks/promotional branding to content via its posting integrations. Kinetiq's
> platform render profiles (esp. `tiktok`) strip overlay branding accordingly.

## Policy notes

- Free tiers may use your data for training — keep user/personal data off free providers.
- Free tiers change without notice. The router must never hard-depend on a single free
  provider; fallback chains are mandatory.
- Add any new provider here (and to the router config) before merging a connector.
- Last verified: **2026-08-18**. Always confirm current limits at the provider before
  building a workflow on a specific free tier.