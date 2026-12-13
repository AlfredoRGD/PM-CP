# Backlog — Consola PM

Fuente: el plan acordado (215 tareas, épicas E0–E10, acciones H y validaciones V) se conserva íntegro en [`plan-original-215.md`](plan-original-215.md). Este fichero fija **el orden nuevo** que pidió Alfred el 2026-12-13 ("empecemos desde la parte del frontal, utilizando el prototipo, y de ahí bajaremos al backend") y añade las épicas de frontal F1–F3.

Convenciones: cada historia tiene criterios de aceptación verificables; cada criterio se convierte en una prueba que lleva su `REQ-…`. H = acción tuya (accesos, permisos, claves). V = validación tuya en pantalla.

## Orden

| #    | Épica                                                                | Estado                   | Termina en                                    |
| ---- | -------------------------------------------------------------------- | ------------------------ | --------------------------------------------- |
| 1    | **F1 Frontal en modo demo** (13 pantallas del prototipo)             | Hecha, pendiente de V-01 | Recorres la demo sin credenciales             |
| 2    | **F2 Cierre del frontal**                                            | Siguiente                | Capturas contra el prototipo y accesibilidad  |
| 3    | **F3 Contrato de puertos**                                           | Pendiente                | El contrato del backend está fijado y probado |
| 4    | E0 Cimientos (parte Python: uv, ruff, mypy, import-linter, esquemas) | Pendiente                | `check` en verde para el núcleo               |
| 5    | E1 Simulador                                                         | Pendiente                | Todo se prueba sin credenciales               |
| 6    | E2 API local + adaptador HTTP del frontal                            | Pendiente                | La demo funciona contra la API y el simulador |
| 7–14 | E3–E10 (mitad backend de cada épica)                                 | Pendiente                | V-02 … V-09                                   |

El harness de E0 (AGENTS, CLAUDE, HARNESS, constitución, puertas, CI) ya está hecho para la parte TypeScript.

## F1 — Frontal en modo demo (hecha)

Spec: [`SPEC-UI-1`](../specs/SPEC-UI-1/spec.md). Pruebas: `pnpm test` (50 en verde).

| Historia                       | Criterios de aceptación (resumen)                                                                  | REQ                         |
| ------------------------------ | -------------------------------------------------------------------------------------------------- | --------------------------- |
| F1-1 Marco, menú y sesión      | Menú agrupado con la pantalla activa marcada; aviso de demo en todas; sin sesión redirige a entrar | REQ-UI-001/002/003          |
| F1-2 Inicio                    | Cuatro proyectos; solo CS Level con Jira; carga sobre capacidad                                    | REQ-UI-005                  |
| F1-3 Conexiones                | Estado y motivo; token caducado en rojo; "Probar" actualiza                                        | REQ-UI-006                  |
| F1-4 Errores                   | Una lectura fallida muestra error con "Reintentar"                                                 | REQ-UI-007                  |
| F1-5 Igualación                | Solo se enlazan parejas confirmadas                                                                | REQ-UI-010                  |
| F1-6 Coherencia de estados     | Diferencias / sin clasificar / coherentes; instrucción manual para Jira; nunca escribe en Jira     | REQ-UI-011, REQ-JIR-001/002 |
| F1-7 Diccionario               | Clasificar un estado lo saca de la lista y habilita guardar                                        | REQ-UI-012                  |
| F1-8 Homologación de campos    | Muestra lo pendiente de decidir                                                                    | REQ-UI-013                  |
| F1-9 Capacidad                 | Persona y equipo netos de días libres                                                              | REQ-SPR-001                 |
| F1-10 Conformar sprint         | Corte por prioridad, interno "Decide tú", margen recalculado                                       | REQ-SPR-002                 |
| F1-11 Nuevas tareas            | Mediana de tareas parecidas; sin apoyo se marca                                                    | REQ-UI-023                  |
| F1-12 Delivery y correo        | Marca lo que sigue en curso o sin relación; correo cliente (Jira) / equipo (ADO)                   | REQ-UI-030, REQ-DEL-001     |
| F1-13 Plan, canario y registro | Sin revisar no hay canario; caducado o vacío no arranca; registro con parciales                    | REQ-UI-040/041/042          |

**V-01 (tú):** `pnpm install && pnpm dev`, abrir http://127.0.0.1:5173/?sesion=1 y recorrer las pantallas. Aprobar o corregir SPEC-UI-1.

## F2 — Cierre del frontal

| Historia                                     | Criterios de aceptación                                                                                         | Origen                 |
| -------------------------------------------- | --------------------------------------------------------------------------------------------------------------- | ---------------------- |
| F2-1 Pruebas de Generar sprint y Capacidad   | Given la demo, When abro cada pantalla, Then los totales coinciden con el prototipo (REQ-UI-020/021/022 nuevos) | spec §9                |
| F2-2 Capturas automáticas                    | Una imagen por ruta en `docs/evidence/` y su par del prototipo                                                  | E2-16                  |
| F2-3 Accesibilidad                           | axe en cada ruta sin infracciones graves                                                                        | E2-17                  |
| F2-4 Informe de diferencias con el prototipo | `docs/acceptance/F1.md` lista cada diferencia visible                                                           | E2-18                  |
| F2-5 Asistentes de conexión (solo UI)        | Formulario de Entra y de token de Jira; el token nunca se muestra ni se guarda en el navegador                  | E3-14/15 (mitad UI)    |
| F2-6 Sesión caducada en línea                | Aviso y volver a entrar sin perder la pantalla                                                                  | E3-17 (mitad UI)       |
| F2-7 Escenarios de demo                      | Escenarios con nombre por URL: sprint a medias, parejas dudosas, delivery incompleta, capacidad excedida        | E1-20 (espejo en demo) |

## F3 — Contrato de puertos (puente al backend)

| Historia                                | Criterios de aceptación                                                                                                                                       |
| --------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| F3-1 Suite de contrato por puerto       | Cada puerto tiene una suite que pasa contra el adaptador demo y fallará contra uno incompleto (control negativo)                                              |
| F3-2 Borrador OpenAPI desde los puertos | `docs/api/openapi.yaml` cubre cada método de cada puerto; revisión contra la API 7.1 de Azure DevOps y la de Jira                                             |
| F3-3 Casos dorados de las reglas        | JSON con los ejemplos de capacidad, conformado, estimación, diccionario y delivery; las pruebas TS los consumen y el núcleo Python los reutilizará (ADR-0003) |
| F3-4 Adaptador HTTP vacío               | `infrastructure/http*.ts` que implementa los puertos y falla con un error claro; seleccionable por configuración, sin tocar la UI                             |

## Después: E0–E10

Se ejecutan como en `plan-original-215.md`, con estos ajustes:

- E2-07 a E2-14: la parte de interfaz está hecha en F1; queda la API (`/session`, `/projects`), el cliente generado y conectar el adaptador HTTP.
- E3-13, E6, E7, E8, E9: las pantallas existen; cada tarea de pantalla pasa a "conectar con la API y pasar el contrato".
- Las acciones H y validaciones V no cambian. Las que dependen de ti y bloquean: H-05/H-06 inicio de sesión real, H-07 descubrimiento real, H-08 primera escritura real, H-09 contenido real del diccionario y la homologación.
