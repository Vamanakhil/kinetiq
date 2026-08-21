# Contributing to Kinetiq

Thanks for your interest in Kinetiq — an AI-native technical media engine. This guide
covers how to set up your environment, what we expect from contributions, and how to
get changes merged.

**Table of contents**

- [Code of Conduct](#code-of-conduct)
- [What we work on](#what-we-work-on)
- [Development environment](#development-environment)
  - [Prerequisites](#prerequisites)
  - [One-shot setup](#one-shot-setup)
  - [Manual setup](#manual-setup)
- [Project structure](#project-structure)
- [Branching strategy](#branching-strategy)
- [Commit conventions](#commit-conventions)
- [Code standards](#code-standards)
- [Testing](#testing)
- [Pull request workflow](#pull-request-workflow)
- [Review checklist](#review-checklist)
- [Versioning & releases](#versioning--releases)

## Code of Conduct

All contributors must follow our [Code of Conduct](CODE_OF_CONDUCT.md). Be
respectful, assume good intent, and build with the community.

## What we work on

Check the [issues](https://github.com/vamanakhil/kinetiq/issues) for `good first issue`
and `help wanted` labels. The roadmap lives in [docs/PRD.md](docs/PRD.md). If you want
to build a new subsystem or change the architecture, open an issue first to align with
maintainers — the compiler pipeline (research → script → Content IR → render → QA →
publish) is opinionated by design.

## Development environment

### Prerequisites

- **macOS** or **Linux**. Windows via WSL2 works but is community-supported.
- **mise** — the single toolchain manager for the whole repo.

```bash
# macOS
brew install mise
# Linux
curl https://mise.run | sh

eval "$(mise activate zsh)"   # add to ~/.zshrc
```

- **Homebrew** (macOS only) — optional, for local services (Postgres, Redis, MinIO).
  The compiler pipeline needs none of them. We deliberately run **no Docker**.

### One-shot setup

```bash
git clone <your-fork> Kinetiq && cd Kinetiq
make setup
```

`make setup` is idempotent. It:

1. installs every pinned tool via `mise install` (node, bun, python, uv, ffmpeg)
2. installs TypeScript deps with **bun** and Python deps with **uv**
3. generates `.env` from `.env.example`
4. on macOS with Homebrew: also starts local services and seeds the database
   (`make setup --with-services` to force it)

> Prefer a GUI for databases? Install [DBngin](https://dbngin.com) (free) and skip the
> brew services step — see [docs/INSTALLATION.md](docs/INSTALLATION.md).

### Manual setup

```bash
mise install
bun install
uv sync --all-packages
cp .env.example .env
./scripts/seed.sh        # optional — only for the DB-backed platform stack
```

## Project structure

```
apps/            Next.js dashboard + FastAPI backend
packages/py/     Python libs (uv workspace): sdk, content-brain, research, script-engine,
                 storyboard, qa-engine, publisher, analytics
packages/ts/     TypeScript libs (bun workspace): content-ir, motion-engine,
                 caption-engine, thumbnail-engine, brand
workers/         media-worker (VHS/Playwright/Remotion/FFmpeg), ai-worker (LLM/research)
infra/local/     Homebrew service manifests + management scripts
scripts/         setup, services, seed, healthcheck
docs/            PRD, architecture, IR spec, installation, free-tier guide, glossary
```

## Branching strategy

- `main` is protected and always deployable. You cannot push to it directly.
- Branch names: `feat/`, `fix/`, `chore/`, `docs/`, `refactor/`, `perf/` followed by a
  short kebab-case slug.

```bash
git checkout -b feat/terminal-demo-scenes
```

## Commit conventions

We use **Conventional Commits**. This drives the auto-generated changelog.

```
feat(script-engine): add acting-direction JSON schema
fix(render-engine): normalize audio loudness before mux
docs(prd): clarify Phase 2 scoring formula
chore(deps): bump remotion to 4.0
```

Allowed types: `feat`, `fix`, `docs`, `refactor`, `perf`, `test`, `build`, `ci`, `chore`,
`revert`. Breaking changes append `!` (e.g. `feat(content-ir)!: v2 schema`).

## Code standards

- **TypeScript/React** — formatted and linted by **Biome** (`bunx biome check .`).
  Typecheck with `bunx tsc -p tsconfig.base.json --noEmit`. No `any` where avoidable.
- **Python** — **ruff** (`uv run ruff check .`) and **mypy --strict**
  (`uv run mypy packages/py`). Type hints required on all public APIs.
- **Docs** — keep `docs/` in sync when behavior changes; no dead links.
- **No comments unless they explain *why*** — prefer self-documenting code.

## Testing

- Python: `uv run pytest`
- TypeScript: `bun test`
- End-to-end: `bunx playwright test` (browser capture)
- New subsystems require unit tests; new render paths require at least one golden-output
  integration test (fixtures under `tests/fixtures/`).

## Pull request workflow

1. Open a PR against `main`. Link the issue it resolves.
2. CI runs lint, typecheck, and tests on every PR — all must pass.
3. Request review. Maintainers use [CODEOWNERS](.github/CODEOWNERS).
4. After approval, the `release-drafter` workflow drafts the next release notes from your
   conventional commits.

Keep PRs small and focused. One logical change per PR; split large work.

## Review checklist

Reviewers check for:

- [ ] Correct behavior per the linked issue
- [ ] Tests cover the change (and fixtures where relevant)
- [ ] No secrets or API keys committed
- [ ] New providers/free-tier endpoints are registered in `docs/FREE-TIER.md`
- [ ] Schema changes are reflected in `docs/IR-SPEC.md`
- [ ] Conventional commit messages
- [ ] No unrelated refactors mixed in

## Versioning & releases

Kinetiq follows **Semantic Versioning** (`MAJOR.MINOR.PATCH`).

- `MAJOR` — breaking changes to the Content IR schema or public API
- `MINOR` — new subsystems, formats, or provider connectors
- `PATCH` — bug fixes, docs, non-breaking improvements

Releases are cut from `main` by maintainers using the release-drafter workflow; every
release includes a changelog entry in [CHANGELOG.md](CHANGELOG.md).