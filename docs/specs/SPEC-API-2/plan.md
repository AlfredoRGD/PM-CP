---
spec: SPEC-API-2
status: approved
adrs: [ADR-0008 (propuesto, FastAPI)]
---

# Plan — API local (E2)

- Ubicación: `packages/adopm_api` (aplicación), `packages/adopm_ado` (lector mínimo: listar proyectos), `packages/adopm_core` (puerto de lectura de proyectos y modelo `Project`). Pruebas en `tests/py/api/`.
- Reglas de capas (ADR-0006): `adopm_api` importa `adopm_core`, `adopm_ado`, `adopm_rail`; nadie importa `adopm_api`; ningún paquete importa `tools/` (el simulador se alcanza solo por HTTP y dirección configurada).
- Seguridad: enlace a `127.0.0.1`; middleware que comprueba `Host` (403) y token de sesión (401); excepciones: salud e inicio de sesión. Token aleatorio en memoria; el token del emisor del simulador nunca sale del proceso ni se registra (redacción en logs).
- Sesión: `POST /session` pide token de lectura al emisor del simulador; guarda sesión en memoria; `DELETE` la borra.
- Operaciones no implementadas: una ruta por cada operación de `docs/api/openapi.json` que responde «no implementado» con su `operationId`; prueba de que cada operación del contrato tiene ruta (implementada o reservada).
- Contrato: `docs/api/openapi.json` pasa a incluir esquemas de respuesta de `/session` y `/portfolio/projects`; prueba que valida respuestas reales contra ellos; comprobación existente de deriva (SPEC-API-1) se mantiene.
- Cliente: tipos generados en `apps/web/src/app/api-client/`; script `pnpm api:client` y comprobación de deriva dentro de `pnpm check`.
- Adaptador HTTP del frontal: ya existe (F3, `VITE_API_URL`); se ajusta a los esquemas y a «no implementado» (error con reintento, sin ejemplo).
- Demo: `pnpm demo` arranca simulador, API y `pnpm dev` con `VITE_API_URL`; humo con Playwright. Evidencia y axe reutilizan los guiones de F2 (rutas `/login` y `/`).
- Pruebas: cliente `urllib`/`httpx` según ADR contra la API en puerto libre y simulador real en puerto libre; cada REQ en el nombre del test.
