# Kinetiq Glossary

| Term | Definition |
|---|---|
| **Content IR** | The versioned JSON contract between the AI planning layer and deterministic renderers. See `docs/IR-SPEC.md`. |
| **Compiler (vs generator)** | The principle that AI emits structured IR which deterministic renderers turn into video, rather than a model generating a video directly. |
| **Fact pack** | Research artifact: `{ project, github, license, description, installation, verified_facts[], sources[] }`. Every scripted claim links here. |
| **Provenance** | The ability to trace any claim/visual/command back to its source (fact pack, repo, release). |
| **Content score** | `novelty + usefulness + visual_demonstrability + audience_relevance + discussion_potential + trend_relevance + search_demand − saturation`. |
| **Acting directions** | Per-line delivery cues (`energy`, `pause_after`, `emphasis`) that make narration sound human rather than robotic. |
| **Canonical narrator** | The single, consistent voice used across all Kinetiq videos (Kokoro ID or a Miso one-shot clone). |
| **Kinetic captions** | Captions that animate word-by-word in sync with speech timestamps. |
| **BrandProfile** | Central definition of name, logo, fonts, colors, terminal theme, caption style, voice, sound, watermark rules. |
| **Platform render profile** | A variant of the master render (e.g., TikTok-safe, no overlay branding) for a specific platform. |
| **VHS tape** | A `.tape` script that deterministically records a terminal session to GIF/MP4/WebM. |
| **Bulldoze / BullMQ** | Redis-backed job queue used by the API and workers. |
| **Connector + capability matrix** | Publishing design: each platform connector declares what it supports (upload/schedule/draft/analytics) instead of pretending one API publishes everywhere. |
| **Content fitness** | Weighted analytics score: retention + share rate + save rate + follower conversion + comment quality. |
| **Editorial radar** | Dashboard view of which topics/formats are trending for your audience (from analytics). |
| **Modular monolith** | One deployable backend with clearly separated internal modules (packages), plus dedicated workers. |
| **Dogfood → productize** | The strategy of using Kinetiq to build our own channel before turning it into a product. |
| **Mise** | Polyglot runtime + task + environment manager (`.mise.toml`); replaces nvm/pyenv/direnv/Makefile. |
| **Tiered voice routing** | Kokoro (local default) → Miso ("real human") → Fish/ElevenLabs (premium). |
| **Hybrid LLM routing** | Ollama (local) → Groq → Gemini → OpenRouter free tiers. |