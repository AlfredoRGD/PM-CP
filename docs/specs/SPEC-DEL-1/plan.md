---
spec: SPEC-DEL-1
status: draft
adrs: []
---

# Plan — Delivery y correo (E9)

- Núcleo: módulos `delivery_audit`, `delivery_content`, `delivery_plan`, `delivery_email` en `packages/adopm_core/src/adopm_core/` (reglas puras, sin I/O). Lectura de ADO y pull requests vía `packages/adopm_ado` (conversión E4-12). Pruebas en `tests/py/core/` y `tests/py/api/`.
- Plan: se expresa solo como `PlanRequest` (modelo E5-04); la validación de transición usa `validateOnly` (E5-12). Aplicar queda en el flujo de planes (E5).
- Correo: portar `apps/web/src/delivery/domain/email.ts` a Python; los casos dorados (F3-3, ADR-0003) se comparten en un JSON leído por Vitest y pytest. Nunca hay envío: sin cliente SMTP ni API de correo.
- API: rutas en `packages/adopm_api` siguiendo el patrón de SPEC-API-2 (operación reservada «no implementado» hasta tener ruta); el contrato `docs/api/openapi.json` gana esquemas de respuesta y las operaciones nuevas (open question 5).
- Frontal: `apps/web/src/delivery/infrastructure/httpDelivery.ts` ya existe; se ajusta al contrato (error con reintento, sin ejemplo). El cliente se regenera con `pnpm api:client`.
- Demo/evidencia: escenario «delivery incompleta» con `pnpm demo`; `pnpm evidence` y `pnpm a11y` sobre `/delivery`.
- Sin dependencias nuevas ni ADR. Si T-DEL-001 necesitara una librería de correo o de plantillas: HALT `architecture`.
