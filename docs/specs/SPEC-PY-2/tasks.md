---
spec: SPEC-PY-2
plan_approved: true
generated_at: 2026-12-14
---

# Tasks — Cierre de E0 (ganchos y `adopm init`)

> Spec aprobada por Alfred el 2026-12-14. `package.json`, `pyproject.toml` y `uv.lock` incluidos en `files:` por su tarjeta cmsg_01HU1tDAaYatWy1GX5HZC9Lb2P58eTXRey3DvnMBR1wEdr; ampliar más exige nueva aprobación.

### T-PY-006 — Configuration validator for staged files

status: done
type: architecture
adr: ADR-0007
refs: REQ-PY-008
depends_on:
risk: low
files: packages/adopm_store/, uv.lock, tests/py/
may_create:
verify: pnpm test:py -k REQ_PY_008
notes: decide el esquema por tipo de fichero; devuelve la ruta del campo erróneo. uv.lock y el pyproject del almacén por ADR-0007 (aceptado por Alfred, tarjeta cmsg_01HU1tDAaYatWy1GX5HZC9Lb8qj2ra5V2oqiwZjeLWYJKp). Un fichero mal formado lo gestiona T-PY-007.

### T-PY-007 — Pre-commit, pre-push and install command

status: todo
type: architecture
adr: ADR-0007
refs: REQ-PY-007, REQ-PY-009, REQ-PY-010
depends_on: T-PY-006
risk: low
files: scripts/, package.json, tests/py/
may_create: scripts/githooks/
verify: pnpm test:py -k "REQ_PY_007 or REQ_PY_009 or REQ_PY_010"
notes: ganchos nativos (spec §9.1). package.json añade `hooks:install`; requiere aprobación de Alfred (spec §9.3). El hook pre-commit llama al validador de T-PY-006.

### T-PY-008 — `adopm init`

status: todo
type: architecture
adr: ADR-0007
refs: REQ-PY-011, REQ-PY-012
depends_on: T-PY-006
risk: low
files: packages/adopm_store/, pyproject.toml, uv.lock, tests/py/
may_create:
verify: pnpm check:py
notes: comando `adopm` en el pyproject del almacén (spec §9.2); pyproject.toml/uv.lock requieren aprobación de Alfred (spec §9.3).
