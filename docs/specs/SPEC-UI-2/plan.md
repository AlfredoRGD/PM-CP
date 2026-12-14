---
spec: SPEC-UI-2
status: approved
approved_by: Alfred (decision card in the project thread, cmsg_01HU1tDAaYatWy1GX5HZC9LbUdbEzaNH9zioajuMG1TFLv, option "Aprobar ambas y seguir")
adrs: [ADR-0002, ADR-0005]
---

# Plan — Cierre del frontal (F2)

- REQ-UI-020/021/022: integration tests on existing screens (`renderApp`); fix only what the tests prove wrong.
- REQ-ACC-001: `ConnectionSetupPort` in `access/application/ports.ts` (saveJiraToken, saveEntraIds) returning only metadata; demo adapter keeps nothing readable. UI form clears the field after save.
- REQ-ACC-002: `SessionPort.onExpired` + inline dialog in `access/ui`; demo scenario `sesion-caduca` triggers it.
- REQ-UI-008: `scenarioFromUrl` returns a scenario name; demo adapters take scenario data. Unknown → default + notice.
- REQ-UI-050/051: Playwright (using the system Chrome) + `@axe-core/playwright`, as dev dependencies — new dependencies, ADR-0005 proposed; tasks `type: architecture`.
