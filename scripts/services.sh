#!/usr/bin/env bash
#
# Local service manager — postgres, redis, minio (all native, no Docker).
#   services.sh {start|stop|restart|status|health}
#
set -euo pipefail

# ── helpers ──────────────────────────────────────────────────────────────────
info()  { printf '\033[1;36m%s\033[0m\n' "$*"; }
ok()    { printf '\033[1;32m%s\033[0m\n' "$*"; }
warn()  { printf '\033[1;33m%s\033[0m\n' "$*"; }
die()   { printf '\033[1;31m%s\033[0m\n' "$*" >&2; exit 1; }

if ! command -v brew >/dev/null 2>&1; then
  die "Homebrew is required for managed local services (https://brew.sh).
On Linux, install the services natively instead:
  sudo apt install -y postgresql redis minio     # Debian/Ubuntu
  sudo dnf install -y postgresql-server redis    # Fedora
The video compiler itself does NOT need these services."
fi

POSTGRES_FORMULA="postgresql@17"
SERVICES=(redis minio)

# Detect an already-running Postgres on 5432 (e.g. DBngin / Postgres.app).
pg_already_running() { command -v pg_isready >/dev/null 2>&1 && pg_isready -q -h localhost -p 5432 2>/dev/null; }
redis_already_running() { command -v redis-cli >/dev/null 2>&1 && redis-cli -h localhost ping 2>/dev/null | grep -q PONG; }
minio_already_running() { curl -fsS "http://localhost:9000/minio/health/live" >/dev/null 2>&1; }

ensure_formula() {
  local formula="$1"
  if brew list --versions "$formula" >/dev/null 2>&1; then
    return 0
  fi
  info "installing $formula via Homebrew…"
  brew install "$formula"
}

start_all() {
  if pg_already_running; then
    ok "postgres already running (5432) — skipping"
  else
    ensure_formula "$POSTGRES_FORMULA"
    brew services start "$POSTGRES_FORMULA" >/dev/null
    info "waiting for postgres…"
    for _ in $(seq 1 15); do pg_already_running && break; sleep 1; done
    pg_already_running || die "postgres did not become ready — check 'brew services list'"
    ok "postgres running (5432)"
  fi

  if redis_already_running; then
    ok "redis already running (6379) — skipping"
  else
    ensure_formula redis
    brew services start redis >/dev/null
    redis_already_running || die "redis did not become ready"
    ok "redis running (6379)"
  fi

  if minio_already_running; then
    ok "minio already running (9000) — skipping"
  else
    ensure_formula minio
    brew services start minio >/dev/null
    info "waiting for minio…"
    for _ in $(seq 1 15); do minio_already_running && break; sleep 1; done
    minio_already_running || warn "minio not ready yet — check 'brew services info minio'"
    ok "minio running (9000 API / 9001 console)"
  fi
}

stop_all() {
  brew services stop minio >/dev/null 2>&1 || true
  brew services stop redis >/dev/null 2>&1 || true
  brew services stop "$POSTGRES_FORMULA" >/dev/null 2>&1 || true
  ok "stopped minio, redis, postgres (brew services)"
}

status_all() {
  printf '%-12s %s\n' "postgres" "$(pg_already_running && echo 'UP' || echo 'down')"
  printf '%-12s %s\n' "redis" "$(redis_already_running && echo 'UP' || echo 'down')"
  printf '%-12s %s\n' "minio" "$(minio_already_running && echo 'UP' || echo 'down')"
}

health_all() {
  status_all
  echo
  info "postgres:"; pg_already_running && pg_isready -h localhost -p 5432 || warn "  postgres is down"
  info "redis:";    redis-cli -h localhost ping 2>/dev/null || warn "  redis is down"
  info "minio:";    curl -fsS "http://localhost:9000/minio/health/live" >/dev/null 2>&1 && echo "  live" || warn "  minio is down"
}

case "${1:-}" in
  start)  start_all ;;
  stop)   stop_all ;;
  restart) stop_all; start_all ;;
  status) status_all ;;
  health) health_all ;;
  *) die "usage: services.sh {start|stop|restart|status|health}" ;;
esac