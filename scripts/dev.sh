#!/usr/bin/env bash
#
# Run the full dev stack: API (:8000) + web (:3000) + ai-worker + media-worker.
# Ctrl-C stops everything.
#
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

info() { printf '\033[1;36m%s\033[0m\n' "$*"; }
die()  { printf '\033[1;31m%s\033[0m\n' "$*" >&2; exit 1; }

command -v mise >/dev/null 2>&1 || die "mise required"
command -v bun >/dev/null 2>&1 || die "bun not found — run 'make setup' first"

PIDS=()
cleanup() {
  printf '\n\033[1;33mstopping dev stack…\033[0m\n'
  for pid in "${PIDS[@]:-}"; do kill "$pid" >/dev/null 2>&1 || true; done
  exit 0
}
trap cleanup INT TERM

info "starting API (FastAPI :8000)…"
uv run --directory apps/api uvicorn app.main:app --reload --port 8000 &
PIDS+=("$!")

info "starting web (Next.js :3000)…"
bun run --cwd apps/web dev &
PIDS+=("$!")

info "starting ai-worker…"
uv run --directory workers/ai-worker python -m kt_ai_worker.main &
PIDS+=("$!")

info "starting media-worker…"
bun run --cwd workers/media-worker dev &
PIDS+=("$!")

info "dev stack up — Ctrl-C to stop."
wait