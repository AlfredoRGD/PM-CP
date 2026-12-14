---
spec: SPEC-SIM-1
status: approved
adrs: []
---

# Plan — Simulador (E1)

- Ubicación: `tools/sim/{ado,jira,tokens,seed,scenarios}/` y `tools/record.py`, `tools/contract_check.py`; pruebas en `tests/py/sim/`. Ningún paquete de `packages/` importa `tools/` (contrato import-linter, pendiente de aprobación).
- Servidores: biblioteca estándar (`http.server.ThreadingHTTPServer`, `json`), enlazados a `127.0.0.1`. Estado en memoria cargado desde la semilla (YAML/JSON, mismo formato que los esquemas de `schemas/`).
- Cada petición pasa por un middleware común: cabeceras de límite (REQ-SIM-010), fallos por cabecera (011), comprobación de token (014). Un solo módulo `tools/sim/common.py`.
- ADO: rutas bajo `/{org}/{project}/_apis/…` versión 7.1; subconjunto WIQL por analizador mínimo (cuatro filtros); JSON Patch con `test /rev`.
- Jira: `/rest/api/3/…` solo lectura; contador de escrituras rechazadas expuesto en una ruta de pruebas.
- Pruebas: cliente `urllib` contra el servidor levantado en un puerto libre; cada REQ-SIM-xxx en el nombre del test.
- Arranque conjunto: script `pnpm sim` (`uv run python -m tools.sim`), tres puertos locales.
- Datos: ficticios; escenarios con los mismos nombres que `?escenario=` del frontal.
- Grabación/fidelidad: solo contra muestras en `tests/py/sim/samples/`.
