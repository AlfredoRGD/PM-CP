---
spec: SPEC-PY-2
status: approved
approved_by: Alfred (decision card in the project thread, cmsg_01HU1tDAaYatWy1GX5HZC9Lb2P58eTXRey3DvnMBR1wEdr, option "Aprobar con ganchos nativos")
adrs: []
---

# Plan — Cierre de E0 (ganchos y `adopm init`)

- Ganchos nativos (pregunta 1 de la spec): `scripts/githooks/pre-commit` y `scripts/githooks/pre-push`, más el `commit-msg` existente enlazado; `scripts/install-hooks.sh` fija `core.hooksPath` (idempotente). Sin dependencias nuevas, sin ADR.
- `pre-commit`: sobre los ficheros preparados, `prettier --check`, `ruff format --check` y `ruff check` según extensión, `scripts/secret_scan.sh`, `scripts/gate_no_suppress.sh` y el validador de esquemas de configuración.
- Validador de esquemas: función en `adopm_store` (lee YAML/JSON, elige esquema por tipo de fichero, devuelve la ruta del campo erróneo); la usan el gancho y `adopm init`. Reutiliza los esquemas de `schemas/`.
- `pre-push`: `pnpm check`.
- `adopm init`: `adopm_store.cli` (`argparse`, sin dependencias) escribe la plantilla y la valida con el mismo validador antes de dar por buena la salida.
- Pruebas: los ganchos se prueban en un repositorio Git temporal con errores sembrados (control negativo); `init` en un directorio temporal.
- Riesgos: el gancho de envío repite lo que hace CI (aceptado, es el objetivo de E0-10); tiempo de `pnpm check` en el envío.
