#!/usr/bin/env bash
#
# Database bootstrap + seed (idempotent).
#   seed.sh           create db if missing, run migrations, seed data
#   seed.sh --reset   drop + recreate + reseed
#
set -euo pipefail

# ── helpers ──────────────────────────────────────────────────────────────────
info()  { printf '\033[1;36m%s\033[0m\n' "$*"; }
ok()    { printf '\033[1;32m%s\033[0m\n' "$*"; }
warn()  { printf '\033[1;33m%s\033[0m\n' "$*"; }
die()   { printf '\033[1;31m%s\033[0m\n' "$*" >&2; exit 1; }

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

DB_NAME="${DATABASE_NAME:-kinetiq}"
MIGRATIONS="infra/local/migrations"

# Locate psql (postgresql@17 is keg-only → check the formula prefix first).
PSQL="$(command -v psql 2>/dev/null || true)"
if [[ -z "$PSQL" ]] && brew --prefix postgresql@17 >/dev/null 2>&1; then
  PSQL="$(brew --prefix postgresql@17)/bin/psql"
fi
[[ -n "$PSQL" ]] || die "psql not found — install postgresql@17 (or add it to PATH)"
[[ -x "$PSQL" ]] || die "psql not executable at $PSQL"

db_exists() {
  "$PSQL" -lqt 2>/dev/null | cut -d '|' -f 1 | grep -qw "$DB_NAME"
}

if [[ "${1:-}" == "--reset" ]]; then
  info "resetting database '$DB_NAME'…"
  "$PSQL" -d postgres -c "DROP DATABASE IF EXISTS $DB_NAME;" >/dev/null
  ok "dropped"
fi

if ! db_exists; then
  info "creating database '$DB_NAME'…"
  "$PSQL" -d postgres -c "CREATE DATABASE $DB_NAME;" >/dev/null
  ok "created"
fi

info "running migrations…"
for f in "$MIGRATIONS"/*.sql; do
  [[ -e "$f" ]] || continue
  info "  applying $(basename "$f")"
  "$PSQL" -d "$DB_NAME" -v ON_ERROR_STOP=1 -f "$f" >/dev/null
done
ok "migrations applied"

# Seed MinIO buckets if mc is available (idempotent).
MC="$(command -v mc 2>/dev/null || true)"
if [[ -n "$MC" ]]; then
  for b in kinetiq-media kinetiq-assets kinetiq-renders; do
    if ! "$MC" ls "local/$b" >/dev/null 2>&1; then
      "$MC" mb "local/$b" >/dev/null 2>&1 && info "  created bucket $b" || warn "  could not create bucket $b (is mc configured?)"
    fi
  done
else
  warn "mc not found — skipping MinIO bucket bootstrap (optional for dev)"
fi

ok "database '$DB_NAME' seeded"