---
spec: SPEC-STA-1
status: draft
adrs: []
---

# Plan — Panel de estado funcional

- Generador en Node sin dependencias: `scripts/status/` (`build.mjs` lee fuentes y calcula; `render.mjs` produce HTML). Pruebas con `node --test` (`scripts/status/*.test.mjs`), encadenadas en `pnpm check` como `test:status`.
- Fuentes: `apps/web/src/shared/ui/routes.ts` (pantallas y etiquetas del menú), `docs/api/openapi.json` (operaciones), `packages/adopm_api/src/adopm_api/reserved_routes.py` (no implementadas; se extrae con expresión regular de la tupla `RESERVED_OPERATIONS`), nombres de prueba en `apps/web/src/**/*.test.*`, capturas en `docs/evidence/`, informes en `docs/acceptance/`.
- Datos escritos una vez: `docs/status/mapa.yaml` (pantalla → operaciones, épica, V-xx, informe, REQ) y `docs/status/validaciones.yaml` (V-01..V-09; solo Alfred). YAML mínimo leído con un lector propio de claves simples para evitar dependencia (o JSON si se prefiere; decidir en T-STA-001 y anotarlo).
- Salida: `docs/status/estado.html`, determinista (sin fecha de generación; la fecha es la del último commit) para que la comprobación de deriva sea estable.
- Sin dependencias nuevas, sin ADR, sin tocar CI.
