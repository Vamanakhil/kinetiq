# Security Policy

## Supported versions

Kinetiq is pre-1.0. We support the latest `main` and the latest tagged release.

| Version | Supported          |
| ------- | ------------------ |
| main    | :white_check_mark: |
| < 1.0   | :white_check_mark: (latest release only) |

## Reporting a vulnerability

**Do not open a public issue.** Please report privately using GitHub's security
advisory feature (Repository → Security → Report a vulnerability), or email the
maintainers directly.

Please include:

- The affected file(s) and version
- A description of the vulnerability and its impact
- A minimal reproduction (steps or a small script)
- Your suggested fix, if you have one

You should receive an acknowledgment within **72 hours**. We aim to triage and reply
with a plan within **7 days**.

## Scope

In scope: the Kinetiq source code, setup scripts, and the API surface.

Out of scope: secrets you put in `.env`, third-party model weights (Kokoro, Miso, Ollama,
etc.), and the upstream tools we orchestrate (VHS, Playwright, Remotion, FFmpeg).

## Security expectations

- API keys and OAuth tokens are stored **encrypted at rest** (`TOKEN_ENCRYPTION_KEY`,
  AES-256-GCM). Never commit keys to the repository.
- Free-tier providers are for development; production content should not ship user data
  to providers without consent — see [docs/FREE-TIER.md](docs/FREE-TIER.md).
- Generated content must follow each platform's branding/watermark guidelines (e.g.
  TikTok's logo caution) — see `docs/PRD.md` § Publishing.

## Responsible disclosure

We will fix confirmed vulnerabilities, credit reporters (with consent), and publish
details after a fix is available. Thank you for helping keep Kinetiq safe.