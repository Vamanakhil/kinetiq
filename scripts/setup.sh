#!/usr/bin/env bash
#
# Kinetiq one-shot setup — idempotent, safe to re-run.
#   mise install → local services → deps → .env → database → seed
#
set -euo pipefail

# ── helpers ──────────────────────────────────────────────────────────────────
info()  { printf '\033[1;36m%s\033[0m\n' "$*"; }
ok()    { printf '\033[1;32m%s\033[0m\n' "$*"; }
warn()  { printf '\033[1;33m%s\033[0m\n' "$*"; }
die()   { printf '\033[1;31m%s\033[0m\n' "$*" >&2; exit 1; }

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

# ── prerequisites ───────────────────────────────────────────────────────────
command -v brew >/dev/null 2>&1 || die "Homebrew is required: https://brew.sh"
command -v mise >/dev/null 2>&1 || die "mise is required: brew install mise && eval \"\$(mise activate zsh)\""

# ── 1) toolchain via mise ───────────────────────────────────────────────────
info "[1/6] Installing toolchain via mise…"
mise install
ok "toolchain ready ($(mise current node 2>/dev/null || echo 'node') / $(mise current python 2>/dev/null || echo 'python'))"

# ── 2) local services ───────────────────────────────────────────────────────
info "[2/6] Ensuring local services (postgres, redis, minio)…"
./scripts/services.sh start

# ── 3) dependencies ─────────────────────────────────────────────────────────
info "[3/6] Installing TypeScript dependencies (bun)…"
bun install
ok "bun install done"

info "Installing Python dependencies (uv, all workspace packages)…"
uv sync --all-packages
ok "uv sync done"

# ── 4) environment ──────────────────────────────────────────────────────────
info "[4/6] Generating .env (if missing)…"
if [[ ! -f .env ]]; then
  cp .env.example .env
  ok ".env created from .env.example — add free-tier API keys later if you want (see docs/FREE-TIER.md)"
else
  ok ".env already exists — leaving it untouched"
fi

# ── 5) database ─────────────────────────────────────────────────────────────
info "[5/6] Bootstrapping database…"
./scripts/seed.sh

# ── 6) done ─────────────────────────────────────────────────────────────────
info "[6/6] Setup complete."
cat <<'EOF'

  ┌───────────────────────────────────────────────────────────────┐
  │  Kinetiq is ready.                                           │
  │                                                               │
  │    make dev          run API (:8000) + web (:3000) + workers │
  │    make healthcheck  verify every service                    │
  │    make services     start/stop postgres+redis+minio         │
  │                                                               │
  │  Add free-tier keys (Groq, Gemini, OpenRouter, Miso) in .env │
  │  for higher quality LLM/voice routing.                       │
  └───────────────────────────────────────────────────────────────┘
EOF