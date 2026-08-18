# Kinetiq Governance

Kinetiq is a community project. This document describes how decisions are made and how
maintainership works. It is intentionally lightweight — we optimize for shipping useful
software, not bureaucracy.

## Principles

1. **The compiler, not the generator.** Every architectural decision should preserve the
   core insight: AI produces a structured *Content IR*, and deterministic renderers turn
   that IR into video. Ideas that fight this design need a strong argument.
2. **Provenance over confidence.** Every factual claim in generated content must trace to
   a source in the fact pack. Contributions that weaken provenance tracking are unlikely
   to merge.
3. **Local-first, free-tier-smart.** The system runs fully locally (no Docker) and only
   uses free-tier or clearly-licensed external APIs. Anything that silently routes data
   to paid providers must be opt-in.
4. **Dogfood → productize.** We prove Kinetiq by producing content with it before
   expanding scope.

## Roles

- **Maintainers** — merge PRs, cut releases, own the roadmap, enforce the Code of
  Conduct. Currently the founding team.
- **Contributors** — anyone who opens issues, PRs, or docs improvements. Becoming a
  maintainer is earned by sustained, high-quality contributions and is decided by
  existing maintainers.

## Decision process

- **Day-to-day changes** — made through the normal PR workflow in [CONTRIBUTING.md](CONTRIBUTING.md).
- **Significant changes** (new subsystems, Content IR schema breaks, provider defaults) —
  require a **Request for Comments** issue describing the proposal, tradeoffs, and
  migration path. Maintainers reach a lazy-consensus: at least one maintainer approves
  and no maintainer vetoes within 7 days.
- **Disagreements** — resolved by discussion, then maintainer consensus. Failing that,
  the project lead has the final word. All decisions are recorded in the issue thread.

## Releases

Releases follow [SemVer](CONTRIBUTING.md#versioning--releases) and are cut from `main`
by maintainers using the release-drafter workflow. Every release is summarized in
[CHANGELOG.md](CHANGELOG.md).

## Contributor conduct

Governance is subordinate to the [Code of Conduct](CODE_OF_CONDUCT.md). Any governance
decision that enables harassment or bad-faith behavior is invalid.