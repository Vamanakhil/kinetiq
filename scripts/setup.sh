#!/usr/bin/env bash
#
# Kinetiq one-shot setup — idempotent, safe to re-run.
#   mise install → deps → .env → (optional) local services + database
#
# Cross-platform: macOS (full stack incl. brew services) and Linux
# (compiler pipeline only — postgres/redis/minio are not required to compile).
#
# Usage: ./scripts/setup.sh [--with-services]
#
set -euo pipefail

# ── helpers ──────────────────────────────────────────────────────────────────
info()  { printf '\033[1;36m%s\033[0m\n' "$*"; }
ok()    { printf '\033[1;32m%s\033[0m\n' "$*"; }
warn()  { printf '\033[1;33m%s\033[0m\n' "$*"; }
die()   { printf '\033[1;31m%s\033[0m\n' "$*" >&2; exit 1; }

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

OS="$(uname -s)"
WITH_SERVICES="${1:-}"

# ── prerequisites ────────────────────────────────────────────────────────────
if ! command -v mise >/dev/null 2>&1; then
  case "$OS" in
    Darwin) die "mise is required: brew install mise && eval \"\$(mise activate zsh)\"" ;;
    *)      die "mise is required: curl https://mise.run | sh && echo 'eval \"\$(~/.local/bin/mise activate zsh)\"' >> ~/.zshrc" ;;
  esac
fi

# ── 1) toolchain via mise ───────────────────────────────────────────────────
info "[1/4] Installing toolchain via mise (node, bun, python, uv, ffmpeg)…"
mise install
ok "toolchain ready"

# ── 2) dependencies ─────────────────────────────────────────────────────────
info "[2/4] Installing TypeScript dependencies (bun)…"
bun install
ok "bun install done"

info "Installing Python dependencies (uv, all workspace packages)…"
uv sync --all-packages
ok "uv sync done"

# ── 3) environment ──────────────────────────────────────────────────────────
info "[3/4] Generating .env (if missing)…"
if [[ ! -f .env ]]; then
  cp .env.example .env
  ok ".env created from .env.example — zero API keys needed to compile"
else
  ok ".env already exists — leaving it untouched"
fi

# ── 4) local services (optional) ────────────────────────────────────────────
info "[4/4] Local services (postgres / redis / minio)…"
if [[ "$WITH_SERVICES" == "--with-services" ]]; then
  ./scripts/services.sh start
  info "Bootstrapping database…"
  ./scripts/seed.sh
elif [[ "$OS" == "Darwin" ]] && command -v brew >/dev/null 2>&1; then
  ./scripts/services.sh start || warn "services failed — the compiler still works without them"
  info "Bootstrapping database…"
  ./scripts/seed.sh || warn "seed failed — run './scripts/seed.sh' later if you need the DB"
else
  warn "skipped — not needed for the compiler pipeline."
  warn "  The video compiler runs fully offline with no database."
  warn "  For the full platform stack on Linux:"
  warn "    sudo apt install -y postgresql redis minio   # then: ./scripts/services.sh start"
fi

# ── done ─────────────────────────────────────────────────────────────────────
info "Setup complete."
cat <<EOF

  ┌───────────────────────────────────────────────────────────────┐
  │  Kinetiq is ready.                                           │
  │                                                               │
  │    make dev          run API (:8001) + web (:3100) + workers │
  │    make compile      render a test video (fully offline)      │
  │    make healthcheck  verify every service                    │
  │                                                               │
  │  Dashboard: http://localhost:3100/compile                    │
  └───────────────────────────────────────────────────────────────┘
EOF