---
name: Pull Request
about: Submit changes to Kinetiq
title: ""
labels: []
assignees: []
---

## What & why

<!-- One or two sentences: what this changes and why. Link the issue: "Closes #NN". -->

## Type of change

- [ ] feat (new subsystem/format/capability)
- [ ] fix (bug)
- [ ] refactor
- [ ] docs
- [ ] chore / build / ci
- [ ] **Breaking change to Content IR** (requires RFC — see GOVERNANCE.md)

## Checklist

- [ ] CHANGELOG.md updated under `[Unreleased]`
- [ ] Tests added/updated and passing (`make test`)
- [ ] Lint + typecheck passing (`make lint`, `make typecheck`)
- [ ] Docs updated where behavior changed (incl. `docs/IR-SPEC.md` for schema changes)
- [ ] New provider/free-tier endpoint registered in `docs/FREE-TIER.md`
- [ ] No secrets or API keys committed

## Verification

<!-- What did you run / check? `make healthcheck`, a sample render, a Playwright run, etc. -->

## Screenshots / outputs

<!-- Attach render output, terminal tape, or screenshots for visual changes. -->