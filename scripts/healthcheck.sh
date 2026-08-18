#!/usr/bin/env bash
#
# Healthcheck — verifies every service + app endpoint.
#
set -uo pipefail

ok()    { printf '\033[1;32m%-12s %s\033[0m\n' "ok" "$*"; }
warn()  { printf '\033[1;33m%-12s %s\033[0m\n' "warn" "$*"; }
fail()  { printf '\033[1;31m%-12s %s\033[0m\n' "FAIL" "$*"; }

RC=0

check() {
  local label="$1"; shift
  if "$@" >/dev/null 2>&1; then ok "$label"; else fail "$label"; RC=1; fi
}

check "postgres"   sh -c 'command -v pg_isready >/dev/null && pg_isready -q -h localhost -p 5432 || psql -h localhost -p 5432 -d kinetiq -c "select 1" >/dev/null'
check "redis"      sh -c 'command -v redis-cli >/dev/null && redis-cli -h localhost ping | grep -q PONG'
check "minio"      curl -fsS "http://localhost:9000/minio/health/live"
check "api /health"  curl -fsS "http://localhost:8000/health"
check "web /"        curl -fsS -o /dev/null "http://localhost:3000"

echo
if [[ "$RC" -eq 0 ]]; then
  printf '\033[1;32mKinetiq is healthy.\033[0m\n'
else
  printf '\033[1;31mSome services are down — run scripts/services.sh status and check logs.\033[0m\n'
fi
exit "$RC"