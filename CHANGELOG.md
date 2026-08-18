# Changelog

All notable changes to Kinetiq are documented here. Format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and versioning follows
[Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added

- **Project foundation** — full open-source monorepo scaffold for Kinetiq, an AI-native
  technical media engine.
- **Toolchain** — `mise` as the single runtime/task/env manager (`.mise.toml`) pinning
  Node 24, Bun 1.3, Python 3.14, uv, FFmpeg 8, VHS, ttyd, git, gh, jq.
- **Local-only infrastructure** — no Docker. Homebrew-managed PostgreSQL 17 (+pgvector),
  Redis 7, and MinIO with idempotent `scripts/setup.sh` and `scripts/services.sh`.
- **Hybrid AI routing** — `LLMProvider` abstraction: local Ollama default with free-tier
  fallbacks (Groq, Google AI Studio/Gemini, OpenRouter).
- **Tiered voice engine** — `VoiceProvider`: Kokoro-82M (local, offline, Apache-2.0)
  default + Miso TTS 8B "real human" tier (one-shot narrator clone) + optional
  Fish/ElevenLabs premium.
- **Free research sources** — GitHub REST API, HN Firebase + Algolia HN Search,
  Google News RSS, Reddit JSON documented in `docs/FREE-TIER.md`.
- **Docs** — PRD, architecture, Content IR spec, local installation guide, glossary.
- **OSS hygiene** — MIT license, Contributor Covenant Code of Conduct, security policy,
  governance, contribution guide, issue/PR templates, CODEOWNERS, FUNDING.yml,
  changelog-enforce and release-drafter workflows.
- **Code scaffolds** — Next.js dashboard, FastAPI API, 8 Python packages, 5 TypeScript
  packages, and two workers (media + AI).

### Changed

- Working project name promoted from internal codename *FORGE* to **Kinetiq**.

### Fixed

- Nothing yet — this is the first release.

### Removed

- Docker Compose; all infrastructure now runs as native local processes.