---
spec: SPEC-STORE-1
status: draft
adrs: [pendiente: dependencias de tiempo de ejecución del almacén y los lectores (T-STO-401)]
---

# Plan — Almacén, lectura y alta de proyecto (E4)

- Ubicación (existentes, verificados): `packages/adopm_store` (vacío), `packages/adopm_ado` (`projects.py`), `packages/adopm_jira` (vacío), `packages/adopm_core` (`projects.py`), `packages/adopm_api` (`app.py`, `projects_routes.py`, `reserved_routes.py`). Pruebas en `tests/py/store/`, `tests/py/ado/`, `tests/py/jira/`, `tests/py/api/`; el simulador por HTTP, nunca importado (contrato `no-package-uses-tools`).
- Almacén: `adopm_store` carga cada YAML contra `schemas/*.schema.json`; escritura a fichero temporal + `os.replace`; commit con `git` por `subprocess`. Sin acceso a red.
- Lectores: `adopm_ado` y `adopm_jira` sobre un transporte común por paquete (no hay módulo compartido: la regla de capas lo impide; si hiciera falta, vive en `adopm_core` solo como puerto). Jira: lista blanca de rutas y métodos antes de enviar.
- Dominio: modelos mínimos de ítem e iteración en `adopm_core/models.py` (§9.2 de la spec); los lectores devuelven solo esos modelos.
- Descubrimiento: función pura en `adopm_core` que compara lo leído con el fichero existente y devuelve la diferencia; la escritura la hace el almacén solo en la aceptación.
- API: rutas `/onboarding/*` y `/projects/{id}/summary` añadidas al contrato (`docs/api/openapi.json`), con esquemas, cliente regenerado (patrón SPEC-API-2).
- Frontal: asistente en `apps/web/src/portfolio/ui/` y puerto nuevo en `application/ports.ts`, adaptador demo y adaptador HTTP; pantalla añadida a `docs/status/mapa.json`.
- Seguridad: tokens solo por parámetro, nunca en logs; sin credenciales reales.
- Orden sugerido: 401→404 (almacén), 405→408 y 409→411 (transportes, en paralelo), 412/413, 414/415, 416→420.
