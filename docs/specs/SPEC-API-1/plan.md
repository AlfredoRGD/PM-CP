---
spec: SPEC-API-1
status: approved
approved_by: Alfred (decision card in the project thread, cmsg_01HU1tDAaYatWy1GX5HZC9LbP4o3Rvz22q6scgDVQaYqbo, option "Aprobar y ampliar alcance")
adrs: [ADR-0002, ADR-0003]
---

# Plan — Contrato de puertos (F3)

- Contract suites: `apps/web/src/<ctx>/application/<port>.contract.ts` exports `describe<Port>Contract(name, makeAdapter)`; `infrastructure/*.contract.test.ts` runs it on the demo adapter; a deliberately broken adapter in the test proves it can fail.
- Contract document: `docs/api/openapi.json` (JSON, no YAML dependency). Operation ids = `<context>.<method>`. Drift check: a test reads the document and the list of port methods (`app/contract.ts`, one typed map per port so the compiler keeps it complete).
- Safety check: test over the document — `/jira/**` GET only; non-GET only under `/plans/**`, `/session/**`, `/connections/**`.
- Golden cases: `docs/golden/*.json`; domain tests load them (Vite JSON import).
- HTTP adapter: `infrastructure/http*.ts` per context using `fetch`, base URL from `VITE_API_URL`; `app/httpServices.ts`; `main.tsx` picks demo or HTTP. Errors surface through existing `AsyncView`.
