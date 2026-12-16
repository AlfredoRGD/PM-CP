---
spec: SPEC-WRITE-1
status: draft
adrs: [ADR pendiente: formato y huella del registro encadenado (propuesto en T-WRI-001)]
---

# Plan — Carril de escritura (E5)

- Ubicación: pasos, inversos, verificación, constructor, huella, comprobaciones, aplicación y registro en `packages/adopm_rail` (hoy vacío); tipos mínimos de paso en `packages/adopm_core`; cliente de escritura en `packages/adopm_ado` (clase aparte); rutas en `packages/adopm_api`. Pruebas en `tests/py/rail/` (nuevo), `tests/py/ado/`, `tests/py/api/`.
- Capas (ADR-0006): `adopm_rail` importa `adopm_core`; el cliente de escritura vive en `adopm_ado`, y un contrato nuevo de `.importlinter` (protegido) prohíbe importarlo salvo desde `adopm_rail` (REQ-WRI-008). Nadie importa `tools/`.
- Orden de aplicación: huella y caducidad → comprobaciones locales → token de escritura (por plan) → canario (primer paso, `test /rev`, relectura) → resto en serie sin reintentos → verificación → línea de registro por paso. Estados del plan: los de `schemas/plan.schema.json` (`computed`, `reviewed`, `canary-verified`, `verified`, `discarded`).
- Registro: `audit.jsonl`, una línea JSON por paso aplicado con `prevHash` y `hash` (SHA-256, biblioteca estándar); solo se abre en modo añadir; verificador al arrancar. Extensión de `schemas/audit.schema.json` coordinada con SPEC-PY-1.
- Fallos provocados: cabeceras de prueba del simulador (SPEC-SIM-1, fallos por cabecera) y revisión cambiada a mano en la semilla.
- API: rutas `/plans`, `/plans/latest`, `/plans/{planId}`, `/plans/{planId}/canary`, `/plans/{planId}/rest`, `/plans/{planId}/discard`, `/plans/audit` ya existen en el contrato como reservadas (`docs/api/openapi.json`); se implementan con esquemas de respuesta. Progreso por eventos (§9.4).
- Consola: `apps/web/src/change-plan/` ya cubre la UI en demo; el adaptador HTTP del puerto `ChangePlanPort` se ajusta a los esquemas y a los eventos. Sin ejemplos cuando hay API.
- Riesgo: las tareas que envían cambios o deciden la cadena son `risk: high` y no corren desatendidas (HARNESS §10).
- Pruebas: simulador real en puerto libre; propiedades para inverso (aplicar y deshacer); un test por REQ con el ID en el nombre.
