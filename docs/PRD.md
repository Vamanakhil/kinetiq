# Kinetiq — Product Requirements Document

**Status:** Draft v0.1 · **Owner:** Founding team · **Last updated:** 2026-08-18

> *An AI-native technical media engine. Research once. Demonstrate automatically. Explain
> beautifully. Publish everywhere. Learn from the audience.*

---

## 1. Vision

Kinetiq is a **content operating system for technical creators**. It takes an idea as
small as *"make a 35-second reel about fzf"* and produces a complete, branded, fact-checked
short video with terminal demonstrations, narration, kinetic captions, motion graphics,
thumbnail, QA, and multi-platform publishing — then reads the analytics to decide what to
make next.

Kinetiq is **not** an "AI video generator #847". The product is the **system**: domain
intelligence (what developers care about, how Linux actually works), deterministic
production automation (a *compiler*, not a dice roll), distribution (connectors), and a
feedback loop (analytics → strategy → ideas). That combination — not any single model — is
the moat.

### 1.1 Positioning statement

> For technical content creators who want consistent, high-quality, code-focused short
> videos without a production team, Kinetiq is an AI-native media engine that compiles
> research-backed ideas into branded videos on a proven visual grammar, and gets smarter
> with every publish.

### 1.2 North star

**One command → one genuinely excellent 35-second technical reel.** If we can make that
reliable, everything else (dashboard, OAuth, SaaS) is tractable. The video compiler is
Phase 1 and the highest-priority item in this document.

---

## 2. Problem & opportunity

### 2.1 Problem

- Technical short-form content (terminal demos, "under the hood" explainers, open-source
  radar) is high-demand but **expensive to produce** — screen recording, scripting,
  voiceover, captions, motion graphics, thumbnails.
- Generic AI video tools produce **uncertain, off-brand, often-factually-wrong** output
  ("AI confidently explains something that doesn't exist").
- Content creators have **no feedback loop** — they can't learn from retention, shares,
  and saves which formats to double down on.

### 2.2 Opportunity

- Open-source TTS quality has nearly closed the gap with commercial APIs; free LLM tiers
  are genuinely usable; VHS/Remotion/Playwright make scripted capture deterministic.
- A **technical niche** audience is small enough to serve and large enough to monetize
  (B2B sponsorships value 20,000 serious engineers over 500,000 meme viewers).
- The architecture can later be **productized** (tech → AI → education creators) after
  Kinetiq has proven itself producing our own channel — the classic dogfood → SaaS path.

---

## 3. Principles (non-negotiable)

1. **The compiler, not the generator.** The LLM produces a structured **Content IR**
   (JSON). Deterministic renderers turn IR into video. The IR is the contract; the LLM is
   upstream of it.
2. **Provenance over confidence.** Every factual claim in a script traces to a source in
   the research fact pack. Unverifiable claims are flagged, not asserted.
3. **One brand grammar.** Typography, terminal design, captions, transitions, sound, logo,
   and motion are defined once in a `BrandProfile` and consumed by every renderer.
4. **Local-first, free-tier-smart.** Everything runs locally (no Docker). External calls
   default to free tiers and are provider-abstracted with explicit routing.
5. **Feedback closes the loop.** Analytics → content fitness → next content strategy.
   Vanity metrics are rejected in favor of actionable ones.
6. **Human approval in the loop.** AI generates and self-QAs; a human approves before
   publishing (at least initially).
7. **Don't overengineer.** Modular monolith + workers. No 20 microservices, no Kubernetes
   on day one.

---

## 4. Target users & personas

| Persona | Description | Key jobs |
|---|---|---|
| **Solo technical creator** | A developer running a YouTube/IG/TikTok channel about Linux/dev tools | Produce 3–7 shorts/week without a team; consistent quality |
| **Dev-advocate / OSS maintainer** | Wants demos of their own tools | Generate demos, docs GIFs, and release videos from scripts |
| **Agency / team (later)** | Manages several technical channels | Multi-channel brand profiles, approval workflows, scheduling |
| **Educational creator (later)** | Teaches systems/dev concepts | "Under the hood" explainers at scale |

---

## 5. System overview

```
                    KINETIQ
                      │
          ┌───────────▼───────────┐
          │      Content Brain     │  discover + score topics
          └───────────┬───────────┘
                      │
        ┌─────────────┼─────────────┐
        ▼             ▼             ▼
    Research        Script       Storyboard
    (fact pack)     (formats)    (shots/tape)
        │             │             │
        └─────────────┼─────────────┘
                      ▼
            Content IR (JSON contract)
                      │
                Visual Engine
          ┌───────────┼───────────┐
          ▼           ▼           ▼
       Terminal     Browser     Motion
        VHS        Playwright   Remotion
          │           │           │
          └───────────┼───────────┘
                      ▼
                Voice Engine
              Kokoro → Miso → premium
                      │
                      ▼
               Caption Engine
           (word-timed kinetic)
                      │
                      ▼
                Render Engine
               (FFmpeg normalize)
                      │
                      ▼
                QA / Review
           technical + semantic + human
                      │
                      ▼
              Social Publisher
                      │
          ┌───────────┼───────────┐
          ▼           ▼           ▼
       YouTube     Instagram    TikTok
                      │
                      ▼
                Analytics Brain
                      │
                      ▼
                NEXT CONTENT
```

---

## 6. Content IR (the compiler contract)

The intermediate representation is JSON emitted by the script engine and consumed by every
renderer. Full schema in [IR-SPEC.md](IR-SPEC.md). Example:

```json
{
  "topic": "fzf",
  "audience": "linux-developers",
  "duration": 35,
  "hook": { "text": "Your terminal has a search engine." },
  "sections": [
    { "type": "terminal_demo", "command": "fzf", "duration": 8 },
    { "type": "explanation", "text": "fzf is a general-purpose fuzzy finder." },
    { "type": "project_card", "repository": "junegunn/fzf" }
  ],
  "voice": { "style": "confident_technical", "pace": 1.05, "provider": "auto" },
  "visual": { "theme": "kinetiq_terminal_v1" },
  "fact_refs": ["factpack/kinetiq-001#fzf-description"]
}
```

**Why this matters:** `AI → JSON → {terminal, browser, text, voice, caption, motion}
renderers`. Everything becomes deterministic, testable, and brand-consistent.

---

## 7. Subsystem requirements

Priorities: **P0** = Phase 1–2 (must exist for the north star) · **P1** = Phase 3–5 ·
**P2** = Phase 6–8.

### 7.1 Content Brain (P1)

| Requirement | Priority | Acceptance criteria |
|---|---|---|
| Topic discovery from free sources (GitHub API, HN Firebase + Algolia, Google News RSS, Reddit) | P1 | Given a seed brief, returns ≥ 10 candidate topics with source links |
| Evidence gathering per project (README, releases, stars, license, languages) | P1 | Every candidate has a `FactPack` with `verified_facts` + `sources[]` |
| Content scoring formula | P1 | `score = novelty + usefulness + visual_demonstrability + audience_relevance + discussion_potential + trend_relevance + search_demand − saturation`; produces a sortable score per topic |
| Reject saturated/weak topics | P1 | Topics below configurable threshold are filtered with a reason |

### 7.2 Research engine (P1)

| Requirement | Priority | Acceptance criteria |
|---|---|---|
| Fact pack schema with provenance | P0 | `{ project, github, license, description, installation, verified_facts[], sources[] }` |
| Claim → source linkage | P0 | Script IR `fact_refs` resolve to fact-pack entries; unverifiable claims are flagged in QA |
| Installation/demo commands verified | P0 | Commands in terminal demos are validated before render (dry-run in sandbox) |

### 7.3 Script engine (P1)

| Requirement | Priority | Acceptance criteria |
|---|---|---|
| Format library (≥ 4 formats) | P0 | Terminal Trick, Open Source Radar, Under The Hood, Build Log |
| Acting directions in narration | P0 | Lines carry `{ energy, pause_after, emphasis[] }` mapped to voice-provider controls |
| Format → IR compilation | P0 | Every format emits valid Content IR |
| No "AI slop" phrasing | P1 | QA blocks filler ("In today's video…", "let's dive in") |

### 7.4 Storyboard (P1)

| Requirement | Priority | Acceptance criteria |
|---|---|---|
| Shot planning per section | P1 | IR sections map to shots with durations summing to target length ± 5% |
| Visual change cadence | P1 | Default visual change every ≤ 3 s for shorts |

### 7.5 Visual engines (P0/P1)

| Engine | Tool | Requirement | Priority |
|---|---|---|---|
| Terminal | VHS (`.tape` → MP4) | Generate typed, timed, themed terminal sessions deterministically | P0 |
| Browser | Playwright | Cinematic shots: repo open → README scroll → stats highlight → demo → diagram | P1 |
| Motion | Remotion (React components) | `Hook/Terminal/CodeBlock/ProjectCard/Diagram/Stat/Callout/Caption/EndCard` components composed from IR | P0 |

### 7.6 Voice engine (P0)

Provider abstraction:

```
VoiceProvider
 ├── local:kokoro   → default, offline, CPU, Apache-2.0, 54 voices
 ├── miso           → "real human" tier: 8B emotive, one-shot clone ⇒ canonical narrator
 │                    (hosted API or cloud GPU; NOT runnable on 8GB Macs)
 └── fish / elevenlabs → optional premium tier
                     (Fish self-host weights are NON-commercial — use their paid API)
```

| Requirement | Priority | Acceptance criteria |
|---|---|---|
| Provider abstraction with `auto` routing | P0 | `KINETIQ_VOICE_PROVIDER` selects provider; `auto` = Kokoro unless a "human" voice is requested & configured |
| Canonical narrator | P0 | One stable voice/ID across videos; Miso one-shot clone from a 10 s reference |
| Acting directions honored | P1 | energy/pause/emphasis map to provider controls; fallback gracefully when unsupported |
| Word-level timing | P0 | Provider returns per-word timestamps (faster-whisper alignment) for captions |

### 7.7 Caption engine (P0)

| Requirement | Priority | Acceptance criteria |
|---|---|---|
| Kinetic word-timed captions | P0 | Words appear per speech timing from STT alignment |
| Overflow + safe-zone rules | P0 | QA flags caption overflow outside platform safe zones |
| Platform-aware caption styling | P1 | Same captions, platform-specific safe-zone layout |

### 7.8 Thumbnail engine (P1)

| Requirement | Priority | Acceptance criteria |
|---|---|---|
| Deterministic thumbnail system | P1 | AI chooses headline/visual/contrast/composition; a renderer builds it (no free-form image gen) |
| Brand consistency | P1 | Uses BrandProfile fonts/colors/logo |

### 7.9 Render engine (P0)

| Requirement | Priority | Acceptance criteria |
|---|---|---|
| Remotion render + FFmpeg normalization | P0 | Fetch assets → render → loudness normalize → H.264/AAC → 9:16 MP4 |
| Platform render profiles | P1 | `FORGE_MASTER.mp4` → per-platform variants (e.g., TikTok-safe = no watermark overlay) |
| Render as async worker job | P0 | Queue-backed, resumable, status-tracked |

### 7.10 QA engine (P0)

| Requirement | Priority | Acceptance criteria |
|---|---|---|
| Technical QA | P0 | resolution, FPS, duration, codec, audio presence, clipping, black frames, missing assets, caption overflow, safe zones, file size |
| Semantic QA (LLM) | P0 | narration↔visual match; commands correct; terminal output sensible; GitHub facts verified; CTA present; first 2 s strong |
| Approval state machine | P0 | `generated → ai_qa → human_review → approved/rejected → publish` |

### 7.11 Publishing engine (P1)

| Requirement | Priority | Acceptance criteria |
|---|---|---|
| Connector + capability matrix | P1 | Not "one API call publishes everywhere". Each connector declares capabilities (upload, schedule, draft, thumbnail, first_comment, analytics) |
| YouTube connector first | P1 | OAuth, encrypted token storage, upload, schedule, analytics. Note: unverified API projects upload as private — document it |
| Instagram → TikTok later | P2 | Reels via media-container→publish flow; TikTok via Content Posting API (upload-to-draft) |
| Encrypted credentials | P0 | Tokens encrypted at rest (AES-256-GCM, `TOKEN_ENCRYPTION_KEY`) |

### 7.12 Analytics engine (P1)

| Requirement | Priority | Acceptance criteria |
|---|---|---|
| Store per-platform metrics | P1 | video_id, platform, impressions, views, watch_time, avg_duration, completion, likes, comments, shares, saves, followers_gained |
| Content fitness score | P1 | weighted: retention + share rate + save rate + follower conversion + comment quality |
| "Why it worked" analysis | P1 | LLM correlates format/hook/demo/cadence against fitness; outputs learnings |
| Feedback into Content Brain | P1 | Learnings feed the next scoring/strategy pass |

---

## 8. Content object model

```
Workspace → Brand → Channel → Topic
                               ├── Research (fact pack)
                               ├── ContentIdea (score, status)
                               ├── Script (format, acting directions)
                               ├── Storyboard (shots)
                               ├── Asset[] (terminal/browser/voice/caption)
                               ├── Render (job, profile, MP4s)
                               ├── Publication (per platform, schedule, status)
                               └── Analytics → Learning
```

Provenance chain: `Idea → Research → Script → Storyboard → Render → Publication →
Analytics → Learning`. Every row keeps references upstream so any claim or visual can be
traced to its source.

---

## 9. Brand profile

Central `BrandProfile` consumed by every renderer:

```json
{
  "name": "Kinetiq",
  "logo": "assets/logo.svg",
  "primary_font": "JetBrains Mono / Inter",
  "colors": ["#0f1117", "#22d3ee", "#f472b6", "#f8fafc"],
  "terminal_theme": "kinetiq_terminal_v1",
  "caption_style": "kinetiq_captions_v1",
  "watermark": { "position": "bottom-right", "platform_exclusions": ["tiktok"] },
  "voice": "kinetiq-narrator",
  "sound_signature": "assets/intro-stinger.wav",
  "intro": "outro_style": "compact_logo"
}
```

Voice persona: *Calm. Curious. Technical. Slightly mischievous. Never overexcited.* No
"GUYS!! YOU WON'T BELIEVE THIS!! 🤯🔥".

---

## 10. Non-functional requirements

| Area | Requirement |
|---|---|
| **Security** | All provider tokens encrypted at rest; `.env` never committed; no secrets in logs |
| **Privacy** | Local-first: user content stays local by default; cloud providers are opt-in and documented (free tiers may train on prompts — see FREE-TIER.md) |
| **Performance** | A 35 s reel end-to-end ≤ 10 min on the reference dev machine (M2, 8 GB) using local Kokoro + VHS + Remotion |
| **Reliability** | Render jobs resumable; provider failures degrade gracefully (LLM/TTS fallback chains) |
| **Observability** | OpenTelemetry traces + Prometheus metrics + Loki logs on all subsystems |
| **Portability** | macOS primary; Linux supported; no Docker anywhere in the dev flow |
| **Accessibility** | Captions are readable (contrast, size), safe-zone aware |

---

## 11. Monetization strategy

Phase-gated: **build the audience first, monetize after.**

1. YouTube revenue (monetization threshold reached)
2. Sponsorships / affiliates (B2B value > generic audiences)
3. Developer tools + courses + workshops
4. Paid community / digital products
5. Later: Kinetiq as a SaaS (tech/AI/education creator brands)

---

## 12. Success metrics

| Metric | Target (6 mo) |
|---|---|
| Content velocity | ≥ 3 videos/week published |
| Human review time per video | ≤ 3 min |
| Avg completion rate | ≥ 60% |
| Avg save/share rate | ≥ 5% combined |
| Follower conversion | ≥ 2% |
| Render success rate | ≥ 95% |
| Semantic QA pass rate | ≥ 90% (post-fix) |
| Fact-provenance coverage | 100% of asserted facts |

---

## 13. Roadmap

| Phase | Scope | Exit criteria |
|---|---|---|
| **0** Brand | Name, logo, typography, visual grammar, voice persona, 4 formats | BrandProfile asset set |
| **1** Video compiler | `JSON → VHS → Remotion → MP4` for one terminal format | One beautiful 9:16 reel generated from a single command |
| **2** Content Brain | research, fact packs, scoring, script engine, storyboard | "fzf" → complete content spec |
| **3** Voice + captions | Kokoro/Miso, word-timed kinetic captions | Narrated video with synced captions |
| **4** Browser automation | Playwright cinematic shots | OSS project video includes GitHub browse shots |
| **5** Dashboard | ideas, research, scripts, review timeline, calendar | Creative-IDE UX, not admin panel |
| **6** Publishing | YouTube → Instagram → TikTok | Scheduled multi-platform publishing |
| **7** Analytics | fitness scoring + "why it worked" | Learnings feed Content Brain |
| **8** Autonomous editorial | daily topic discovery → top-5 → scripts → QA → review queue | "5 videos ready. Approve all." |

**Strategic note:** Phase 1 is the north star and must precede Phases 5–6. Do not build the
dashboard, OAuth, monetization, or SaaS before one command produces a genuinely excellent
reel.

---

## 14. Risks & mitigations

| Risk | Mitigation |
|---|---|
| Editorial quality (hardest problem) | Compiler discipline, provenance, human review, brand grammar, feedback loop |
| Free-tier volatility (models vanish, quota changes) | Provider abstraction + fallback chains; never single-provider |
| Licensing traps (Fish S2 weights non-commercial, XTTS CPML, etc.) | FREE-TIER.md central registry; Kokoro/Miso defaults are commercial-safe |
| Hardware limits (8 GB M2) | Local models sized to fit (Kokoro, small Ollama); heavy models via cloud GPU/API |
| Platform API audit delays (YouTube/TikTok) | Connector + capability matrix; start with YouTube private uploads; schedule via drafts |
| Overengineering | Modular monolith, Phase-gated roadmap, build compiler first |

---

## 15. Out of scope (v0.1)

- Long-form video editing (Premiere competitor) — review timeline only
- Multi-user SaaS tenant model — single-workspace local-first
- Custom voice cloning at scale (only canonical narrator)
- Blockchain/Web3 anything
- Non-technical content verticals

---

## 16. Open questions

1. Canonical narrator: clone a real human voice (10 s reference, consented) or curate from
   Miso's library? → **Decision needed before Phase 3.**
2. YouTube monetization vs. channel start date strategy.
3. Whether to open Phase 8 (autonomous editorial) to community channels.

---

## Appendix A: Free-tier matrix

See [docs/FREE-TIER.md](docs/FREE-TIER.md) — a living registry of every external API we
use, with free limits, the catch, and the commercial-license caveat for each.

## Appendix B: Glossary

See [docs/GLOSSARY.md](docs/GLOSSARY.md).