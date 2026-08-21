# Kinetiq — developer orchestration.
# Toolchain versions are pinned by mise (see .mise.toml).
SHELL := /bin/bash
.PHONY: help setup dev services api web media worker test lint format typecheck db db-up db-down db-reset seed reset clean health install-tools

help: ## Show available targets
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-14s\033[0m %s\n", $$1, $$2}'

install-tools: ## Install the full Kinetiq toolchain via mise
	mise install

deps: ## Install all workspace dependencies (bun + uv)
	bun install
	uv sync --all-packages

setup: ## One-shot setup: toolchain + services + deps + env + db + seed
	./scripts/setup.sh

services: ## Start local services (postgres, redis, minio) via brew
	./scripts/services.sh start

dev: ## Run API + web + workers with live reload
	./scripts/dev.sh

compile: ## Render a test video fully offline (no services, no API keys)
	uv run kt-compile zoxide --format terminal_trick --duration 30 --out output

api: ## Run only the FastAPI backend
	uv run --directory apps/api uvicorn app.main:app --reload --host "$${API_HOST:-0.0.0.0}" --port "$${API_PORT:-8001}"

web: ## Run only the Next.js dashboard
	bun run --cwd apps/web dev

media: ## Run only the media worker (VHS/Playwright/Remotion/FFmpeg)
	bun run --cwd workers/media-worker dev

worker: ## Run only the AI worker
	uv run --directory workers/ai-worker python -m kt_ai_worker

db-up: ## Start postgres + redis + minio
	./scripts/services.sh start

db-down: ## Stop postgres + redis + minio
	./scripts/services.sh stop

db-status: ## Show service status
	./scripts/services.sh status

db-reset: ## Drop and recreate the local database
	./scripts/seed.sh --reset

seed: ## Seed the local database
	./scripts/seed.sh

test: ## Run all tests (python + typescript)
	uv run pytest packages/py -q
	bun test --filter kt-web

lint: ## Lint Python (ruff) and TS (biome)
	uv run ruff check packages/py apps/api workers/ai-worker
	bunx biome check .

format: ## Format Python (ruff) and TS (biome)
	uv run ruff format packages/py apps/api workers/ai-worker
	bunx biome format --write .

typecheck: ## Typecheck TS + Python
	bunx tsc -p tsconfig.base.json --noEmit
	uv run mypy packages/py

healthcheck: ## Verify all services are healthy
	./scripts/healthcheck.sh

reset: ## Stop services, clear local data, re-run setup
	./scripts/services.sh stop
	rm -rf minio-data pgdata
	./scripts/setup.sh

clean: ## Remove generated artifacts and dependencies
	rm -rf node_modules apps/web/.next packages/ts/*/dist
	find . -name '__pycache__' -type d -prune -exec rm -rf {} +