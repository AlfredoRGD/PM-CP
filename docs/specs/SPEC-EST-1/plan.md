---
spec: SPEC-EST-1
status: draft
adrs: []
---

# Plan — Nuevos ítems y estimación (E8)

- Ubicación: dominio puro en `packages/adopm_core/src/adopm_core/sprint/` (búsqueda por referencias, estimador, plantillas, puerto del modelo, construcción del plan); lectura de tareas cerradas en `packages/adopm_ado/` (consulta de E4-08); rutas en `packages/adopm_api/` (sustituyen las reservadas `sprint.parents` y `sprint.proposeTasks`); pantalla ya existente en `apps/web/src/sprint/`. Pruebas en `tests/py/core/`, `tests/py/api/`.
- Capas (ADR-0006): `adopm_core` no importa otros paquetes; `adopm_api` importa `adopm_core`/`adopm_ado`; el simulador solo por HTTP.
- Estimador: misma regla que `estimate.ts`; ambos leen `docs/golden/estimate.json` (ADR-0003). `MIN_REFERENCES = 2`.
- Modelo: `ModelPort.suggest(request) -> suggestion`; `NullModel` devuelve vacío, registra la anotación (campos que se enviarían, sin tokens) y no abre sockets (prueba con guardia de red). Sin adaptador real en esta spec.
- Plan: se construyen pasos `create_item` y `add_relation` del modelo de E5-04/E5-03; el aplicar, la canaria y la verificación pertenecen a E5. Esta spec no escribe en ADO.
- Jira: solo lectura; conversión por los conversores de E7-16 y enlace al nacer por el modelo de E7-01/E7-07.
- Contrato: esquemas de respuesta de las dos operaciones en `docs/api/openapi.json` y regeneración del cliente (`pnpm api:client`, SPEC-API-2).
- Orden: 101 → 102 → 106 en el núcleo; 103/104 en paralelo; 105 tras E7; 107 → 108 → 109.
- Pruebas: cada REQ-EST-xxx en el nombre del test; simulador real en puerto libre para 101, 105 y 107.
