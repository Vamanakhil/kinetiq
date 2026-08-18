# Local infrastructure (no Docker)

Kinetiq runs all infrastructure as **native local processes** managed by Homebrew
services. There is deliberately no `docker-compose.yml` anywhere in this repository.

## Services

| Service | Install | Manage | Ports |
|---|---|---|---|
| PostgreSQL 17 (+ pgvector) | `brew install postgresql@17` | `brew services start postgresql@17` | 5432 |
| Redis 7 | `brew install redis` | `brew services start redis` | 6379 |
| MinIO (S3-compatible) | `brew install minio` | `brew services start minio` | 9000 (API) · 9001 (console) |

Convenience wrapper: `scripts/services.sh {start|stop|status|health}`.

## GUI alternative (macOS)

Prefer a GUI? [DBngin](https://dbngin.com) runs Postgres/Redis/MinIO natively with ~30–50
MB per engine and no Homebrew configuration. If DBngin instances are already running,
`make setup` detects them and skips the brew-service step. Point `.env` at DBngin's
ports.

## Database bootstrap

`scripts/seed.sh` runs `infra/local/migrations/0001_init.sql`, which:

- creates role `kinetiq` and database `kinetiq` (via the `postgres` superuser)
- enables `pgvector` (used for semantic search over topics/learnings)
- creates the core tables (`workspaces`, `brands`, `channels`, `topics`,
  `content_ideas`, ...) with the provenance chain intact
- inserts sample seed rows

### MinIO buckets

Created on first run (idempotent) by `seed.sh` via `mc`:

- `kinetiq-media` — final videos
- `kinetiq-assets` — fonts, logos, fixtures
- `kinetiq-renders` — intermediate renders

See also [docs/INSTALLATION.md](../../docs/INSTALLATION.md) for the full local-only
setup guide.