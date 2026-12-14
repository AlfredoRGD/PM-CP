---
spec: SPEC-AUTH-1
status: draft
adrs: [ADR-0009 (por proponer: msal, msal-extensions, keyring)]
---

# Plan — Autenticación y conexiones (E3)

- Puerto `CredentialProvider` en `packages/adopm_core/src/adopm_core/credentials.py` (sin dependencias). Implementaciones `demo`, `real` y `pat` en `packages/adopm_auth/` (paquete nuevo, ver spec §9.2); `adopm_api` lo importa; nadie importa `adopm_api` (ADR-0006).
- `demo` reutiliza el emisor del simulador por HTTP (`tools/sim/tokens`: `POST /token`); no importa `tools/`.
- `real`: fábrica de `msal.PublicClientApplication` por directorio con una sola caché `msal-extensions`; persistencia tras una interfaz para sustituirla por memoria en pruebas. Pruebas solo con dobles.
- Llavero: `keyring` tras una interfaz; doble en memoria. Caducidad guardada junto al secreto (no en fichero).
- Token de escritura: `get_write_token(plan_id)`; exige un plan en estado de aplicación (concepto de change-plan, E5); hasta E5 se prueba con un doble del registro de planes.
- Comprobación: `adopm_auth.check` devuelve `ConnectionCheck{status, latency_ms, reason}`; decorador `requires_usable_connection`.
- API: `access.list`, `access.check`, `access.saveJiraToken`, `access.saveEntraIds` dejan de ser reservadas; esquemas en `docs/api/openapi.json`; regenerar cliente (`pnpm api:client`).
- Consola: `httpAccess.ts` ya existe; se ajusta a esquemas y errores. Sin cambios de dominio.
- Reglas: ningún token en logs (redacción heredada de SPEC-API-2); ningún agente usa credenciales reales; todo lo real es H-05/H-06.
- Riesgos: dependencias nuevas (ADR); plataforma del llavero distinta de la de Alfred; solape con sdk-mcp-server (spec §11).
- Pruebas: pytest en `tests/py/auth/` y `tests/py/api/`; UI con `renderApp`; REQ en el nombre del test.
