# ADR-0005 — Playwright and axe for evidence and accessibility

- Status: accepted
- Date: 2026-12-14
- Deciders: Alfred (decision card, 2026-12-14)

## Context

Alfred validates at interface level and does not read code. He needs visual evidence of every screen next to its prototype board (REQ-UI-050) and an automatic accessibility check (REQ-UI-051). jsdom cannot render layout or take screenshots.

## Decision

Add `@playwright/test` and `@axe-core/playwright` as dev dependencies of `apps/web`, run against the demo build. CI installs the Playwright Chromium; locally the system Chrome may be used. No runtime dependency is added.

## Consequences

Two dev dependencies and a heavier CI job. Screens get real-browser evidence; visual regression stays out of scope (AGENTS §13).
