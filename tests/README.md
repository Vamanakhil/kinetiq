# Tests

Test fixtures and integration/e2e scaffolding for Kinetiq.

## Layout

```
tests/
  fixtures/
    ir/valid/        # valid Content IR documents (schema parity, both languages)
    ir/invalid/      # intentionally-invalid IR (must be rejected)
  integration/       # (Phase 1+) render pipeline integration tests
  e2e/               # (Phase 5+) Playwright dashboard tests
```

- Python tests: `uv run pytest packages/py apps/api -q`
- TypeScript tests: `bun test`
- Content IR parity: `scripts/check_ir_parity.py` (enforced in CI)
- Render golden outputs: `tests/fixtures/` — keep golden files versioned so render
  regressions are caught.

**IR parity rule:** `packages/py/kinetiq-sdk` (Pydantic) and `packages/ts/content-ir`
(Zod) must accept/reject the same fixtures. If you change one, change both.