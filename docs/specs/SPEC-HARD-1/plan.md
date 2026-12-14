---
spec: SPEC-HARD-1
status: draft
approved_by:
adrs: [ADR-propuesto (binario y envoltorio de escritorio)]
---

# Plan — Endurecimiento y empaquetado (E10)

## 0. Constitution check

| Article                | Compliant | Justification                                                  |
| ---------------------- | --------- | -------------------------------------------------------------- |
| I Spec precedes code   | ☐         | Spec en borrador                                               |
| III Dependency rule    | ☑         | Sin contextos nuevos; el servicio estático vive en `adopm_api` |
| IV Ubiquitous language | ☑         | Glosario delta en spec §3                                      |
| VII Jira read-only     | ☑         | Ninguna ruta toca Jira                                         |
| VIII Credenciales      | ☑         | Firma solo en seco; H-11 es acción humana                      |

## 1. Contexto e integración

Transversal (`app` + `access`). Se apoya en E3 (sesión), E4 (logs de transporte, historial git) y E9 (pantalla delivery, última ruta a auditar). Última del grafo.

## 2. Modelo de dominio

Sin agregados nuevos. Regla pura: caducidad por inactividad (`idle_expired(last_seen, now, limit)`) en `adopm_core` o `adopm_api` según spec de E3 (a confirmar).

## 3. Aplicación

| Caso de uso                           | Puertos                                              | REQs        |
| ------------------------------------- | ---------------------------------------------------- | ----------- |
| Auditar estados por ruta              | `renderApp(route, overrides)` (existente, AGENTS §9) | HAR-001     |
| Bloquear por inactividad              | sesión de la API (SPEC-API-2)                        | HAR-002     |
| Copiar / restaurar carpeta de trabajo | almacén de `adopm_store`                             | HAR-005/006 |

## 4. Adaptadores

| Pieza                         | Tecnología                                                      | ADR              |
| ----------------------------- | --------------------------------------------------------------- | ---------------- |
| Logs con rotación y redacción | `logging.handlers.RotatingFileHandler` (stdlib)                 | no               |
| Interfaz servida por la API   | `StaticFiles` del marco web ya aceptado                         | ADR-0008         |
| Lanzador                      | `[project.scripts] consola-pm` + `webbrowser` (stdlib)          | no               |
| Binario                       | PyInstaller                                                     | sí (nuevo, HALT) |
| Escritorio                    | Tauri (Rust)                                                    | sí (nuevo, HALT) |
| Firma                         | guion `scripts/` con `codesign`/`notarytool`, ejecución en seco | H-11             |

## 5. Contratos

Rutas nuevas de copia/restauración (si se exponen) se añaden a `docs/api/openapi.json` y regeneran el cliente (`pnpm api:client`, SPEC-API-2). Alternativa: orden de línea de comandos sin ruta HTTP (Open question a decidir con E4).

## 6. Estrategia de pruebas

| REQ             | Nivel                       | Ubicación                          |
| --------------- | --------------------------- | ---------------------------------- |
| HAR-001         | integración UI              | `apps/web/src/app/states.test.tsx` |
| HAR-002         | unit + e2e con límite corto | `tests/py/api/`, `apps/web/e2e/`   |
| HAR-003/004     | unit/integración            | `tests/py/api/test_logs.py`        |
| HAR-005/006     | unit                        | `tests/py/store/`                  |
| HAR-007/008     | integración/humo            | `tests/py/api/`, `scripts/`        |
| HAR-009/010/011 | humo local; firma en seco   | `scripts/`, `tests/py/`            |
| HAR-012         | lint de spec                | `scripts/gate_spec_lint.sh`        |

## 7. Riesgos

Dependencias no leídas de E3/E4/E9 (interfaces pueden cambiar); solape con el servidor MCP (spec §11); toolchains Rust/PyInstaller no verificados en el entorno; firma imposible sin H-11. Reversión: cada tarea es aditiva y revertible por commit.

## 8. Decisiones

ADR propuesto para PyInstaller y Tauri (T-HAR-107); no se aceptan por agente.
