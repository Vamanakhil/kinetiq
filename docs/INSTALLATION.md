# Installation (local-first, no Docker)

Kinetiq runs **entirely locally**. There is no Docker in the developer flow. This guide
covers three paths:

1. **Quick start** — one-shot script (recommended)
2. **Manual setup** — step-by-step
3. **GUI alternative** — DBngin for databases

> Requirements: macOS (primary) or Linux. **Homebrew** and **mise** are the only
> prerequisites.

## 0. Prerequisites

```bash
# 1) Homebrew (skip if installed)
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"

# 2) mise — the single toolchain manager for the repo
brew install mise

# 3) activate mise in your shell (add to ~/.zshrc or ~/.bashrc)
eval "$(mise activate zsh)"
```

Everything else — Node, Bun, Python, uv, FFmpeg, git, gh — is installed **by mise**
from the pinned versions in `.mise.toml`. No nvm, no pyenv, no manual downloads.

## 1. Quick start (one shot)

```bash
git clone https://github.com/vamanakhil/kinetiq.git
cd kinetiq
make setup
```

`make setup` (idempotent — safe to re-run) does all of the following:

| Step | Command inside setup |
|---|---|
| Toolchain | `mise install` |
| Local services | installs + starts PostgreSQL 17 (+pgvector), Redis, MinIO via Homebrew |
| TS deps | `bun install` |
| Python deps | `uv sync` |
| Env file | copies `.env.example` → `.env` (never overwrites existing) |
| Database | creates `kinetiq` DB, runs migrations, seeds sample data |

Verify everything:

```bash
make healthcheck
```

## 2. Manual setup

```bash
# 1) Toolchain
mise install

# 2) Local services
./scripts/services.sh start        # postgres, redis, minio
./scripts/services.sh status

# 3) Dependencies
bun install
uv sync

# 4) Environment
cp .env.example .env

# 5) Database + seed
./scripts/seed.sh
```

### Optional free API keys

The compiler pipeline works with **zero API keys** — research hits free public
endpoints, narration uses macOS `say`, and rendering is fully offline. LLM keys
(Ollama/Groq/Gemini) only upgrade idea-scoring quality — see [FREE-TIER.md](FREE-TIER.md):

```bash
# edit .env and fill: GROQ_API_KEY, GEMINI_API_KEY, OPENROUTER_API_KEY, ...
```

## 3. GUI alternative (DBngin)

Don't want Homebrew services for databases? Install [DBngin](https://dbngin.com) (free,
from the TablePlus team) — a native macOS app that runs Postgres, Redis, MinIO with ~30–50
MB per engine, in three clicks. Then point `.env` at the instances DBngin creates:

```bash
DATABASE_URL=postgresql://root@127.0.0.1:5432/postgres
REDIS_URL=redis://127.0.0.1:6379
S3_ENDPOINT=http://127.0.0.1:9000
```

Use `make setup` but it will detect the services are already running and skip the brew
service step.

## 4. Running the stack

```bash
make dev            # API (:8001) + web (:3100) + both workers
make api            # FastAPI only
make web            # Next.js only
make services       # start postgres/redis/minio only
```

| Service | URL | Defaults |
|---|---|---|
| Dashboard | http://localhost:3100 | — |
| API (health) | http://localhost:8001/health | — |
| Postgres | localhost:5432 | user/db `kinetiq` |
| Redis | localhost:6379 | — |
| MinIO API / console | localhost:9000 / :9001 | `minioadmin` / `minioadmin` |

Ports are overridable: `API_PORT=8020 WEB_PORT=3200 make dev`. The API binds
`0.0.0.0` by default so it is reachable from your LAN or Tailscale IP; set
`API_HOST=127.0.0.1` to keep it local-only.

## 5. Common tasks

```bash
make db-reset      # drop + recreate + reseed
make test          # pytest + bun test
make lint          # ruff + biome
make typecheck     # tsc + mypy
make healthcheck   # verify all services
make reset         # stop services, clear data, full re-setup
```

## 6. Troubleshooting

| Symptom | Fix |
|---|---|
| `mise: command not found` | Run `eval "$(mise activate zsh)"` or open a new shell |
| Port 5432/6379/9000 in use | `scripts/services.sh stop`, check for other Postgres/Redis installs, or change ports in `.env` |
| `psql: FATAL database kinetiq does not exist` | Run `./scripts/seed.sh` |
| Ollama unavailable (LLM errors) | Start it (`ollama serve`) or set a free-tier key in `.env` — or compile with `enrich: false`; the pipeline never requires an LLM |
| Voice sounds wrong / silent | macOS `say` is the default narrator; check `say "test"` works. Linux users should install `speech-dispatcher` or a Kokoro backend |
| DBngin port conflicts | Use DBngin's per-engine ports and mirror them in `.env` |

## 7. Uninstall

```bash
./scripts/services.sh stop
# remove brew services if you no longer want them:
brew services stop postgresql@17 redis minio
# data lives in: ./pgdata ./minio-data (delete to wipe)
```

See also [CONTRIBUTING.md](../CONTRIBUTING.md) for the contributor setup and
[FREE-TIER.md](FREE-TIER.md) for provider keys.