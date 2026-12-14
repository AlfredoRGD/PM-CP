# PM-CP — Consola PM (Portal PM)

Consola local para operar los proyectos de Azure DevOps (airpricing: CS Level, Operations; Iberia Express: I2, Airlines) y el Jira de Rambla (solo lectura), con todo cambio pasando por plan → revisión → canario → aplicar → verificar → registro.

**Estado:** frontal completo en **modo demostración** (datos de ejemplo, sin credenciales). Backend pendiente: ver [`docs/backlog/BACKLOG.md`](docs/backlog/BACKLOG.md).

## Arrancar la demo

Requisitos: Node 22 y pnpm 10.

```bash
pnpm install
pnpm dev
```

Abre http://127.0.0.1:5173/?sesion=1. Escenarios por URL:

| URL                                             | Qué muestra                  |
| ----------------------------------------------- | ---------------------------- |
| `/?sesion=1`                                    | Entra directamente           |
| `/`                                             | Pantalla de inicio de sesión |
| `/conexiones?sesion=1&escenario=token-caducado` | Token de Jira caducado       |

## Comprobaciones

```bash
pnpm check      # formato, lint, tipos, arquitectura, pruebas, sin supresiones
pnpm coverage   # cobertura de domain/application ≥ 90 %
pnpm secrets    # búsqueda de secretos
pnpm evidence   # capturas de cada pantalla junto al prototipo (docs/evidence)
pnpm a11y       # accesibilidad de cada pantalla
```

## Para agentes

Leer `AGENTS.md`, `HARNESS.md`, `docs/constitution.md` y `CURRENT_STATE.md`. Prototipo de referencia en `docs/prototype/`.
