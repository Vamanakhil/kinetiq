# Installation (local-first, no Docker)

Kinetiq runs **entirely locally**. There is no Docker in the developer flow. This guide
covers three paths:

1. **Quick start** — one-shot script (recommended)
2. **Manual setup** — step-by-step
3. **GUI alternative** — DBngin for databases

> Requirements: **mise** is the only hard prerequisite (macOS or Linux). Homebrew is
> only needed on macOS for the optional local services (postgres/redis/minio) — the
> video compiler itself runs fully offline without any of them.

## 0. Prerequisites

```bash
# macOS
brew install mise

# Linux — one-liner installer
curl https://mise.run | sh

# activate mise in your shell (add to ~/.zshrc or ~/.bashrc)
eval "$(mise activate zsh)"        # Linux: eval "$(~/.local/bin/mise activate zsh)"
```

Everything else — Node, Bun, Python, uv, FFmpeg, git, gh — is installed **by mise**
from the pinned versions in `.mise.toml`. No nvm, no pyenv, no manual downloads.

On Linux, narration needs a TTS engine:

```bash
sudo apt install -y espeak-ng      # Debian/Ubuntu
```

## 1. Quick start (one shot)

```bash
git clone https://github.com/Vamanakhil/kinetiq.git
cd kinetiq
make setup            # toolchain + deps + .env — compiler-ready, no services needed
make compile          # optional proof: renders a test video offline
make setup --with-services   # macOS only: also start postgres/redis/minio + seed DB
```

`make setup` (idempotent — safe to re-run) does all of the following:

| Step | Command inside setup |
|---|---|
| Toolchain | `mise install` (node, bun, python, uv, ffmpeg) |
| TS deps | `bun install` |
| Python deps | `uv sync --all-packages` |
| Env file | copies `.env.example` → `.env` (never overwrites existing) |
| Services + DB | macOS only: brew services + `scripts/seed.sh` (`--with-services`) |

Verify everything:

```bash
make healthcheck
```

## 2. Manual setup

```bash
# 1) Toolchain
mise install

# 2) Dependencies
bun install
uv sync --all-packages

# 3) Environment
cp .env.example .env

# 4) Optional: local services (macOS via Homebrew; see section 3)
./scripts/services.sh start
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