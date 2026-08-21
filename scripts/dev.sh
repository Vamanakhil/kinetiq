#!/usr/bin/env bash
#
# Run the full dev stack: API (:8001) + web (:3100) + ai-worker + media-worker.
# Ctrl-C stops everything.
#
# Ports avoid clashing with other local projects (8000/3000 are commonly taken).
# Override with API_PORT / WEB_PORT.
#
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

API_PORT="${API_PORT:-8001}"
WEB_PORT="${WEB_PORT:-3100}"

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

info "starting API (FastAPI :$API_PORT)…"
uv run --directory apps/api uvicorn app.main:app --reload --host "${API_HOST:-0.0.0.0}" --port "$API_PORT" &
PIDS+=("$!")

info "starting web (Next.js :$WEB_PORT)…"
PORT="$WEB_PORT" bun run --cwd apps/web dev &
PIDS+=("$!")

info "starting ai-worker…"
uv run --directory workers/ai-worker python -u -m kt_ai_worker.main &
PIDS+=("$!")

info "starting media-worker…"
bun run --cwd workers/media-worker dev &
PIDS+=("$!")

info "dev stack up — Ctrl-C to stop."
wait