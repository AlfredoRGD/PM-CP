# Informe: panel de estado funcional (SPEC-STA-1)

**V pendiente de Alfred:** nadie ha validado esta página a mano.

## Cómo verlo

`pnpm status` regenera y `docs/status/estado.html` se abre en el navegador (sin servidor, sin red). `pnpm status:check` falla si la página no coincide con las fuentes y va dentro de `pnpm check`.

## Qué muestra

13 pantallas y 28 operaciones del contrato con Completo / Parcial / Pendiente, la V-xx que las cierra y el informe de aceptación. Hoy: 0 Completo, 13 pantallas Parcial; 4 operaciones Parcial (sesión y proyectos, contra el simulador) y 24 Pendiente («no implementado»). Nada es Completo hasta que cambies a «validada» la V-xx en `docs/status/validaciones.json`.

## Fuentes

Rutas (`routes.ts`), tableros (`e2e/screens.ts`), contrato (`openapi.json`), operaciones reservadas (`reserved_routes.py`), nombres de prueba (REQ en `describe/it`), informes. Escrito a mano solo: `docs/status/mapa.json` (pantalla → operaciones, V, informe) y el registro; el generador falla si falta o sobra algo.

## Diferencias con la spec

JSON en lugar de YAML; la captura no se comprueba (no se versiona), se cita el tablero. Ambas quedan en §8 de la spec. Las cuatro tareas van en un solo commit.

## Limitaciones

«Con pruebas» significa que cada REQ de la pantalla aparece en el nombre de alguna prueba, no que la prueba sea buena. Si cambia la forma de `routes.ts`, `screens.ts` o `reserved_routes.py`, el generador falla en voz alta en vez de adivinar.
