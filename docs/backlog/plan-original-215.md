# Backlog para agentes

Son 215 tareas en 11 épicas. Cada tarea la completa un agente en una sesión, deja un entregable en una ruta concreta y se da por hecha solo cuando su verificación pasa sin intervención humana.

Las épicas van en orden y cada una termina en algo que puedes ver en pantalla. Dentro de una épica, las tareas sin dependencia entre sí pueden repartirse entre agentes en paralelo. Las referencias H y V son tus acciones y tus validaciones.

## E0. Cimientos del repositorio y gobierno de agentes

Deja un repositorio donde un agente no puede fusionar nada que rompa formato, tipos, capas, esquemas o pruebas. No tiene pantalla; termina cuando `just check` pasa y el backlog está volcado a ficheros de tarea.

| ID    | Tarea                                      | Entregable                                                           | Se verifica con                                                 | Depende de           |
| ----- | ------------------------------------------ | -------------------------------------------------------------------- | --------------------------------------------------------------- | -------------------- |
| E0-01 | Inventariar el código existente de `adopm` | `docs/INVENTORY.md`: módulo, estado y destino                        | El fichero lista cada ruta del código recibido                  | H-03                 |
| E0-02 | Raíz del espacio de trabajo de Python      | `pyproject.toml`, `uv.lock`                                          | `uv sync` termina sin error                                     | H-02                 |
| E0-03 | Raíz del espacio de trabajo de TypeScript  | `pnpm-workspace.yaml`, `package.json`                                | `pnpm install` termina sin error                                | H-02                 |
| E0-04 | Punto de entrada de tareas                 | `justfile` con `check`, `test`, `dev`, `sim`, `demo`, `golden`       | `just --list` muestra las seis                                  | E0-02, E0-03         |
| E0-05 | Esqueleto de los ocho paquetes de Python   | `packages/*/pyproject.toml` y módulo vacío                           | Importar cada paquete no falla                                  | E0-02                |
| E0-06 | Formato y tipos                            | Configuración de `ruff` y `mypy` estricto                            | `just check` falla con un error sembrado y pasa sin él          | E0-05                |
| E0-07 | Pruebas y cobertura                        | `pytest`, `hypothesis` y umbral de cobertura para el núcleo          | `just test` informa de cobertura por paquete                    | E0-05                |
| E0-08 | Contratos de capas                         | `.importlinter` con las cinco reglas de dependencia                  | Un import prohibido sembrado rompe `just check`                 | E0-05                |
| E0-09 | Comprobaciones antes de cada commit        | `.pre-commit-config.yaml`                                            | `pre-commit run --all-files` pasa                               | E0-06, E0-08         |
| E0-10 | Comprobaciones antes de cada envío         | Gancho que ejecuta `just check`                                      | Un envío con una prueba en rojo se rechaza                      | E0-09                |
| E0-11 | Reglas para agentes                        | `AGENTS.md`, `CLAUDE.md`, `HARNESS.md` con el protocolo de ejecución | El guion de comprobación del harness pasa                       | E0-04                |
| E0-12 | Estado entre sesiones                      | Ficheros de estado y ganchos de inicio y cierre de sesión            | Una sesión nueva reproduce la tarea en curso                    | E0-11                |
| E0-13 | Plantilla del contrato de tarea            | `docs/tasks/TEMPLATE.md` y validador de formato                      | El validador rechaza una tarea sin verificación                 | E0-11                |
| E0-14 | Volcar este backlog a ficheros             | Un `docs/tasks/<ID>.md` por tarea                                    | El validador encuentra 215 ficheros válidos                     | E0-13                |
| E0-15 | Selector de la siguiente tarea             | `just next`: primera tarea con dependencias cerradas                 | Prueba con un backlog de ejemplo                                | E0-14                |
| E0-16 | Verificador ciego                          | Definición del agente y orden de verificación con control negativo   | Rechaza una tarea de ejemplo con prueba que nunca falla         | E0-13                |
| E0-17 | Registro de bloqueos y decisiones          | `docs/BLOCKED.md`, `docs/DECISIONS.md` y su validador                | El validador exige acción H o decisión en cada entrada          | E0-11                |
| E0-18 | Esquema de organizaciones                  | `schemas/tenant.schema.json` con ejemplo válido e inválido           | Prueba de esquemas                                              | E0-05                |
| E0-19 | Esquema de proyectos                       | `schemas/project.schema.json` con ejemplos                           | Prueba de esquemas                                              | E0-05                |
| E0-20 | Esquema del diccionario                    | `schemas/dictionary.schema.json` con ejemplos                        | Prueba de esquemas                                              | E0-05                |
| E0-21 | Esquema de la homologación                 | `schemas/fieldmap.schema.json` con ejemplos                          | Prueba de esquemas                                              | E0-05                |
| E0-22 | Esquemas de enlaces y pendientes           | `schemas/mapping.schema.json`, `schemas/pending.schema.json`         | Prueba de esquemas                                              | E0-05                |
| E0-23 | Esquemas de plan y registro                | `schemas/plan.schema.json`, `schemas/audit.schema.json`              | Prueba de esquemas                                              | E0-05                |
| E0-24 | Validación de esquemas en cada commit      | Guion enlazado en `pre-commit`                                       | Un YAML inválido impide el commit                               | E0-09, E0-18 a E0-23 |
| E0-25 | Crear la carpeta de trabajo                | Orden `adopm init` y su plantilla                                    | En un directorio temporal, lo creado valida contra los esquemas | E0-18 a E0-23        |

## E1. Simulador

Es la pieza que hace posible trabajar sin credenciales. Imita lo justo de Azure DevOps, Jira y la emisión de tokens para que cada operación, el carril de escritura y la interfaz se puedan probar de extremo a extremo.

| ID    | Tarea                         | Entregable                                                                                   | Se verifica con                                          | Depende de          |
| ----- | ----------------------------- | -------------------------------------------------------------------------------------------- | -------------------------------------------------------- | ------------------- |
| E1-01 | Especificar el simulador      | `docs/specs/simulator.md`: rutas, respuestas y fallos                                        | El validador de especificaciones pasa                    | E0-13               |
| E1-02 | Servidor base de Azure DevOps | `tools/sim/ado/app.py` con ruta de salud                                                     | El servidor arranca y responde                           | E0-05               |
| E1-03 | Datos de partida              | `tools/sim/seed/`: 2 organizaciones, 4 proyectos, equipos, iteraciones e ítems               | La semilla carga sin error                               | E1-02               |
| E1-04 | Tipos, estados y campos       | Rutas de metadatos con plantilla Scrum más el estado Deployed y el tipo Delivery             | Pruebas de contrato de metadatos                         | E1-03               |
| E1-05 | Consultas                     | Subconjunto de WIQL: iteración, estado, tipo y asignado                                      | Pruebas con cuatro consultas                             | E1-03               |
| E1-06 | Lectura de ítems              | Lectura por lotes e historial de cambios                                                     | Pruebas de lote y de historial                           | E1-03               |
| E1-07 | Actualización de ítems        | `PATCH` con JSON Patch, comprobación de `/rev` e incremento de revisión                      | Una revisión distinta se rechaza                         | E1-06               |
| E1-08 | Validación sin guardar        | `validateOnly` y reglas de transición configurables                                          | Una transición prohibida devuelve error sin cambiar nada | E1-07               |
| E1-09 | Creación y relaciones         | Alta de ítem y operaciones sobre `/relations`                                                | Pruebas de hija, relacionada e hipervínculo              | E1-07               |
| E1-10 | Iteraciones                   | Nodos de clasificación y alta en el equipo                                                   | La iteración creada aparece en el equipo                 | E1-03               |
| E1-11 | Capacidad                     | Capacidad por persona y días libres del equipo                                               | Lectura y actualización probadas                         | E1-10               |
| E1-12 | Pull requests                 | Enlaces de ítem a pull request y rama destino                                                | Pruebas con un ítem fusionado y otro no                  | E1-03               |
| E1-13 | Límite de peticiones          | Cabeceras de límite, `Retry-After` y respuesta 429 activables                                | Pruebas de los tres comportamientos                      | E1-02               |
| E1-14 | Fallos provocados             | Corte, error 500 y lentitud por cabecera de prueba                                           | Cada fallo se dispara bajo demanda                       | E1-02               |
| E1-15 | Servidor base de Jira         | `tools/sim/jira/app.py` y semilla del proyecto Rambla                                        | El servidor arranca con la semilla                       | E0-05               |
| E1-16 | Búsqueda e incidencias        | `/myself`, `/search/jql` con `nextPageToken` e `/issue`                                      | Paginación completa probada                              | E1-15               |
| E1-17 | Metadatos de Jira             | Estados, prioridades, tipos, campos y sprints                                                | Pruebas de metadatos                                     | E1-15               |
| E1-18 | Rechazo de escrituras en Jira | Toda escritura devuelve error y queda contada                                                | El contador sube y el dato no cambia                     | E1-15               |
| E1-19 | Emisor de tokens              | Tokens de lectura y de escritura; el simulador exige el de escritura para cambiar            | Escribir con token de lectura se rechaza                 | E1-07               |
| E1-20 | Escenarios con nombre         | `seed/scenarios/`: sprint a medias, parejas dudosas, delivery incompleta, capacidad excedida | Cada escenario carga y pasa su prueba                    | E1-03, E1-15        |
| E1-21 | Arranque conjunto             | `just sim` levanta los tres servidores                                                       | Prueba de humo de las tres rutas de salud                | E1-02, E1-15, E1-19 |
| E1-22 | Grabación anonimizada         | `tools/record.py`: graba respuestas y sustituye nombres e identificadores                    | Con una respuesta de muestra, no queda ningún dato real  | E0-05               |
| E1-23 | Comprobación de fidelidad     | `tools/contract_check.py`: compara grabaciones reales con el simulador                       | Con grabaciones de ejemplo, informa de cada diferencia   | E1-22               |

## E2. Esqueleto visible y modo demostración

Une por primera vez núcleo, API e interfaz, con datos del simulador. Termina en V-01: abres la aplicación, entras y ves tus cuatro proyectos.

| ID    | Tarea                        | Entregable                                                                                 | Se verifica con                                      | Depende de   |
| ----- | ---------------------------- | ------------------------------------------------------------------------------------------ | ---------------------------------------------------- | ------------ |
| E2-01 | Puertos del núcleo           | `adopm_core/ports.py`: credenciales, lectura, escritura, almacén y modelo                  | Tipos estrictos y prueba con dobles                  | E0-08        |
| E2-02 | Modelos básicos              | Proyecto, ítem e iteración en `adopm_core/models.py`                                       | Pruebas de construcción y validación                 | E2-01        |
| E2-03 | API local segura             | Aplicación en `apps/api`: solo `127.0.0.1`, token de sesión, comprobación de `Host`        | Sin token responde 401; con otro `Host`, 403         | E0-05        |
| E2-04 | Sesión de demostración       | `/session` contra el emisor de tokens del simulador                                        | Prueba de inicio y cierre de sesión                  | E2-03, E1-19 |
| E2-05 | Lista de proyectos           | `/projects` leído del simulador                                                            | Devuelve los cuatro proyectos de la semilla          | E2-02, E2-04 |
| E2-06 | Cliente generado             | `libs/api-client` desde el OpenAPI y comprobación de deriva                                | Cambiar una ruta sin regenerar rompe `just check`    | E2-05        |
| E2-07 | Base de la interfaz          | `apps/web` con Vite, React, TypeScript y Fluent UI                                         | La compilación termina sin error                     | E0-03        |
| E2-08 | Tema                         | Colores, tipografía y espaciado del sistema de diseño del prototipo                        | Prueba de instantánea del tema                       | E2-07        |
| E2-09 | Marco de la aplicación       | `AppShell` con el menú agrupado de 13 entradas                                             | Prueba de componente: 13 enlaces y el activo marcado | E2-08        |
| E2-10 | Tabla                        | `DataTable` con cabecera, desbordamiento y totales                                         | Prueba de componente                                 | E2-08        |
| E2-11 | Etiqueta de estado           | `StatusChip` con sus variantes                                                             | Prueba de componente                                 | E2-08        |
| E2-12 | Estados vacío, error y carga | `EmptyState`, `ErrorBanner`, `Skeleton`                                                    | Prueba de componente por estado                      | E2-08        |
| E2-13 | Pantalla de inicio de sesión | Ruta `/login` contra `/session`                                                            | Prueba de extremo a extremo: entra y redirige        | E2-06, E2-09 |
| E2-14 | Pantalla de inicio           | Ruta `/` con la tabla de proyectos                                                         | Prueba de extremo a extremo: cuatro filas            | E2-10, E2-13 |
| E2-15 | Modo demostración            | `just demo`: simulador, API e interfaz con un escenario y un aviso visible de demostración | Prueba de humo: la página carga con el aviso         | E1-21, E2-14 |
| E2-16 | Capturas automáticas         | Guion de Playwright que guarda cada ruta en `docs/evidence/`                               | Genera una imagen por ruta existente                 | E2-15        |
| E2-17 | Accesibilidad automática     | Comprobación con axe en cada ruta                                                          | Ninguna infracción grave                             | E2-16        |
| E2-18 | Informe de la épica          | `docs/acceptance/E2.md` y lista de diferencias con el prototipo                            | El validador de informes pasa; aviso de V-01         | E2-16, E2-17 |

## E3. Autenticación y conexiones

Construye la autenticación real detrás del mismo puerto que usa la demostración. Los agentes la prueban con dobles; el inicio de sesión real lo haces tú en H-05 y H-06. Termina en V-02.

| ID    | Tarea                                | Entregable                                                     | Se verifica con                                              | Depende de    |
| ----- | ------------------------------------ | -------------------------------------------------------------- | ------------------------------------------------------------ | ------------- |
| E3-01 | Proveedor de credenciales conmutable | Implementación de demostración y real tras el mismo puerto     | La API funciona con cualquiera de las dos sin cambios        | E2-01         |
| E3-02 | Caché de tokens cifrada              | Envoltorio de `msal-extensions` con persistencia sustituible   | Pruebas con una persistencia en memoria                      | E3-01         |
| E3-03 | Cliente de Entra por directorio      | Fábrica de `PublicClientApplication` por organización          | Dos directorios producen dos clientes con la misma caché     | E3-02         |
| E3-04 | Silencioso y después interactivo     | Flujo con tiempo de espera y cancelación                       | Pruebas de los tres caminos con un doble de MSAL             | E3-03         |
| E3-05 | Token de escritura ligado a un plan  | `get_write_token(plan_id)`                                     | Pedirlo sin plan en aplicación lanza error                   | E3-04         |
| E3-06 | Credencial de Jira                   | Lectura del llavero con `keyring` y fecha de caducidad         | Pruebas con un llavero en memoria                            | E3-01         |
| E3-07 | PAT de reserva                       | Modo `pat` por organización                                    | Cambiar el modo en configuración cambia el proveedor         | E3-01         |
| E3-08 | Comprobación de conexiones           | Estado, latencia y motivo por conexión                         | Cuatro motivos de fallo distinguidos contra el simulador     | E3-04, E3-06  |
| E3-09 | Comprobación obligatoria             | Decorador que la exige antes de cada operación                 | Una operación de prueba no arranca con la conexión caída     | E3-08         |
| E3-10 | Cierre de sesión                     | Borrado de caché y de tokens en memoria                        | Tras cerrar, no queda token recuperable                      | E3-04         |
| E3-11 | Órdenes de autenticación             | `adopm auth status`, `login`, `logout`                         | Pruebas de las tres órdenes                                  | E3-08, E3-10  |
| E3-12 | Rutas de conexiones                  | `/connections` y `/connections/check`                          | Pruebas de API                                               | E3-08         |
| E3-13 | Pantalla de conexiones               | Ruta `/conexiones` con tabla y botón de probar                 | Prueba de extremo a extremo con un token caducado simulado   | E3-12         |
| E3-14 | Asistente de Entra                   | Formulario que guarda los identificadores en la configuración  | Lo escrito aparece en el fichero y valida contra el esquema  | E3-13         |
| E3-15 | Asistente del token de Jira          | Campo que envía el token al llavero sin pasar por disco ni log | Tras guardarlo, el token no aparece en ningún fichero ni log | E3-13         |
| E3-16 | Inicio de sesión real en la interfaz | Abre el navegador y espera el resultado                        | Prueba con un doble: éxito, cancelación y tiempo agotado     | E3-04, E2-13  |
| E3-17 | Sesión caducada en línea             | Aviso y nuevo inicio de sesión sin perder la pantalla          | Prueba de extremo a extremo con caducidad provocada          | E3-16         |
| E3-18 | Informe de la épica y guion de humo  | `docs/acceptance/E3.md` y `just smoke-auth` para uso tuyo      | El validador pasa; aviso de V-02                             | E3-13 a E3-17 |

## E4. Almacén, lectura y alta de proyecto

Entrega los clientes de lectura, el almacén de configuración y el descubrimiento. Termina en V-03; después, en H-07, lanzas el descubrimiento real.

| ID    | Tarea                           | Entregable                                                                     | Se verifica con                                          | Depende de   |
| ----- | ------------------------------- | ------------------------------------------------------------------------------ | -------------------------------------------------------- | ------------ |
| E4-01 | Carga y validación              | `adopm_store`: lectura de cada fichero contra su esquema                       | Un fichero inválido da un error con ruta y motivo        | E0-25        |
| E4-02 | Escritura atómica               | Fichero temporal y renombrado                                                  | Un corte provocado no deja ficheros a medias             | E4-01        |
| E4-03 | Historial con git               | Commit automático con fecha y motivo al guardar configuración                  | Dos guardados producen dos commits                       | E4-02        |
| E4-04 | Resolución de proyecto          | Búsqueda solo por alias exacto                                                 | Un alias parecido pero distinto da error                 | E4-01        |
| E4-05 | Transporte de Azure DevOps      | `httpx` con tiempos de espera, identificador de petición y redacción de tokens | Ningún token aparece en logs de prueba                   | E2-01        |
| E4-06 | Paginación y lotes              | Lectura de ítems por lotes                                                     | Lectura de 450 ítems del simulador completa              | E4-05        |
| E4-07 | Límite de peticiones            | Respeto de `Retry-After` y lectura de las cabeceras de límite                  | Con el límite activado en el simulador, espera y termina | E4-05, E1-13 |
| E4-08 | Generador de consultas          | Constructor tipado por iteración, estados, tipos y asignado                    | Cuatro consultas comparadas con su texto esperado        | E4-05        |
| E4-09 | Transporte de Jira              | Lista blanca de métodos y rutas                                                | Un intento de escritura falla antes de salir del cliente | E2-01        |
| E4-10 | Búsqueda en Jira                | Paginación con `nextPageToken`                                                 | Tres páginas del simulador recorridas                    | E4-09        |
| E4-11 | Incidencias y metadatos de Jira | Lectura de incidencia, estados, prioridades, tipos, campos y sprints           | Pruebas por cada lectura                                 | E4-09        |
| E4-12 | Conversión desde Azure DevOps   | Respuestas a modelos de dominio                                                | Pruebas con respuestas de la semilla                     | E4-06, E2-02 |
| E4-13 | Conversión desde Jira           | Respuestas a modelos de dominio                                                | Pruebas con respuestas de la semilla                     | E4-11, E2-02 |
| E4-14 | Descubrimiento de Azure DevOps  | Propuesta de `projects/<proyecto>.yaml` como diferencia                        | La propuesta valida y no sobrescribe lo existente        | E4-12, E4-03 |
| E4-15 | Descubrimiento de Jira          | Informe de estados, prioridades, tipos y campos                                | El informe del simulador coincide con su semilla         | E4-13        |
| E4-16 | Rutas de alta                   | `/onboarding`: organización, descubrimiento y aceptación                       | Pruebas de API                                           | E4-14, E4-15 |
| E4-17 | Pantalla de alta de proyecto    | Asistente en tres pasos con la diferencia a la vista                           | Prueba de extremo a extremo: alta de un quinto proyecto  | E4-16        |
| E4-18 | Resumen por proyecto            | `/projects/{id}/summary` con el sprint en curso                                | Pruebas de API                                           | E4-12        |
| E4-19 | Inicio con datos leídos         | La pantalla de inicio usa el resumen                                           | Prueba de extremo a extremo                              | E4-18        |
| E4-20 | Informe de la épica             | `docs/acceptance/E4.md` y `just smoke-discover` para uso tuyo                  | El validador pasa; aviso de V-03                         | E4-17, E4-19 |

## E5. Carril de escritura

La tarea de tres a cinco días del plan anterior queda en 31 unidades. Todo se prueba contra el simulador, con sus fallos provocados. Termina en V-04; la primera escritura real es tuya, en H-08.

| ID    | Tarea                              | Entregable                                                                                       | Se verifica con                                                | Depende de          |
| ----- | ---------------------------------- | ------------------------------------------------------------------------------------------------ | -------------------------------------------------------------- | ------------------- |
| E5-01 | Especificar el carril              | `docs/specs/write-rail.md`: pasos, invariantes y casos de fallo                                  | El validador de especificaciones pasa                          | E0-13               |
| E5-02 | Paso `patch_field`                 | Modelo del paso                                                                                  | Pruebas del modelo                                             | E2-02               |
| E5-03 | Paso `add_relation`                | Modelo del paso                                                                                  | Pruebas del modelo                                             | E2-02               |
| E5-04 | Paso `create_item`                 | Modelo del paso                                                                                  | Pruebas del modelo                                             | E2-02               |
| E5-05 | Paso `create_iteration`            | Modelo del paso                                                                                  | Pruebas del modelo                                             | E2-02               |
| E5-06 | Paso `set_capacity`                | Modelo del paso                                                                                  | Pruebas del modelo                                             | E2-02               |
| E5-07 | Inverso de cada paso               | Función `inverse` por tipo                                                                       | Aplicar y deshacer devuelve el estado inicial, por propiedades | E5-02 a E5-06       |
| E5-08 | Verificación de cada paso          | Función `verify` por tipo                                                                        | Detecta un resultado distinto del esperado                     | E5-02 a E5-06       |
| E5-09 | Constructor de planes              | Lectura de revisión, `test` sobre `/rev` y valor anterior                                        | Plan de referencia estable                                     | E5-02, E4-06        |
| E5-10 | Huella y caducidad                 | Huella del contenido y caducidad a 60 minutos                                                    | Un plan alterado o caducado se rechaza                         | E5-09               |
| E5-11 | Comprobaciones locales             | Operaciones permitidas, `write_enabled` y límite de 100 cambios                                  | Tres pruebas, una por comprobación                             | E5-09, E4-04        |
| E5-12 | Validación en servidor             | Envío con `validateOnly` y recogida de errores                                                   | Una transición prohibida del simulador aparece en el plan      | E5-09, E1-08        |
| E5-13 | Cliente de escritura aislado       | Clase aparte y contrato de capas que impide usarla fuera                                         | Un import sembrado fuera del módulo rompe `just check`         | E4-05, E0-08        |
| E5-14 | Aplicar: comprobaciones de entrada | Huella, caducidad y token de escritura                                                           | Sin token de escritura, el simulador rechaza y se registra     | E5-10, E5-13, E3-05 |
| E5-15 | Aplicar: canario                   | Primer paso, relectura y comparación                                                             | Un canario que no coincide detiene la aplicación               | E5-14, E5-08        |
| E5-16 | Aplicar: resto en serie            | Pasos restantes, uno a uno, sin reintentos                                                       | Un fallo intermedio no se reintenta                            | E5-15               |
| E5-17 | Aplicar: resultado parcial         | Cierre con pasos aplicados, rechazados y motivo                                                  | Con una revisión cambiada, el resultado es parcial y exacto    | E5-16               |
| E5-18 | Registro encadenado                | Escritura de `audit.jsonl` con huella de la línea anterior                                       | Cada paso aplicado deja una línea                              | E5-15, E4-02        |
| E5-19 | Verificador de cadena              | Comprobación al arrancar                                                                         | Una línea alterada se detecta                                  | E5-18               |
| E5-20 | Plan inverso desde el registro     | Generación del plan de deshacer                                                                  | Deshacer un plan aplicado restaura el simulador                | E5-18, E5-07        |
| E5-21 | Fallos provocados                  | Cinco pruebas: revisión distinta, canario fallido, plan caducado, huella alterada y corte de red | Las cinco en verde                                             | E5-17, E1-14        |
| E5-22 | Trinquete de escritura             | Contador de aplicaciones supervisadas por proyecto                                               | Un proyecto nuevo no admite escritura hasta la tercera         | E5-11               |
| E5-23 | Rutas de planes                    | Crear y consultar planes                                                                         | Pruebas de API                                                 | E5-12               |
| E5-24 | Ruta de aplicación                 | Aplicar y emitir progreso por eventos                                                            | Los eventos llegan en orden: canario, resto, verificado        | E5-17, E5-23        |
| E5-25 | Rutas de registro                  | Consultar el registro y pedir un plan de deshacer                                                | Pruebas de API                                                 | E5-20               |
| E5-26 | Diferencia de plan                 | `PlanDiff`: ítem, campo, antes, después y revisión                                               | Prueba de componente                                           | E2-10               |
| E5-27 | Progreso de aplicación             | `RunProgress` con los cinco pasos                                                                | Prueba de componente con eventos simulados                     | E5-24               |
| E5-28 | Pantalla de planes y registro      | Ruta `/planes`                                                                                   | Prueba de extremo a extremo de un plan completo                | E5-26, E5-27, E5-25 |
| E5-29 | Operación de demostración          | Cambio de un campo en un ítem del simulador, solo en modo demostración                           | Produce un plan válido de un paso                              | E5-23               |
| E5-30 | Recorrido completo en demostración | Plan, canario, verificado y deshacer, más el caso de ítem cambiado a mitad                       | Dos pruebas de extremo a extremo                               | E5-28, E5-29        |
| E5-31 | Informe de la épica                | `docs/acceptance/E5.md` y `just smoke-write` para uso tuyo                                       | El validador pasa; aviso de V-04                               | E5-21, E5-30        |

## E6. Sprint

Tres capacidades para los cuatro proyectos: generar el sprint, ver la capacidad y conformar el sprint. No depende de Jira salvo en un punto, que llega en E7. Termina en V-05.

| ID    | Tarea                                    | Entregable                                                      | Se verifica con                                                 | Depende de                 |
| ----- | ---------------------------------------- | --------------------------------------------------------------- | --------------------------------------------------------------- | -------------------------- |
| E6-01 | Arrastre: selección                      | Ítems de una iteración por lista de estados                     | Plan de referencia con el escenario «sprint a medias»           | E4-08, E4-12               |
| E6-02 | Arrastre: hijas y excepciones            | Hijas abiertas incluidas; identificadores excluidos             | Dos pruebas, una por regla                                      | E6-01                      |
| E6-03 | Arrastre: plan                           | Pasos de cambio de iteración                                    | Plan de referencia estable                                      | E6-02, E5-09               |
| E6-04 | Clonado: plan                            | Pasos de creación con asignado y relaciones                     | Plan de referencia estable                                      | E5-04, E6-01               |
| E6-05 | Crear iteración dentro del plan          | Paso de iteración antes de mover o clonar                       | Aplicado en el simulador, la iteración existe y tiene los ítems | E5-05, E6-03               |
| E6-06 | Ruta de vista previa de sprint           | `/sprints/preview`                                              | Pruebas de API                                                  | E6-03, E6-04               |
| E6-07 | Pantalla de generar sprint: formulario   | Proyecto, modo, origen, nombre, fechas, estados y excepciones   | Prueba de componente: validaciones del formulario               | E6-06                      |
| E6-08 | Pantalla de generar sprint: vista previa | Lo que se mueve y lo que se queda, y salto a planes             | La vista previa coincide con el plan creado                     | E6-07, E5-28               |
| E6-09 | Recorrido de generar sprint              | Demostración de principio a fin                                 | Prueba de extremo a extremo                                     | E6-08                      |
| E6-10 | Capacidad: cálculo puro                  | Días laborables, días libres propios y del equipo               | Pruebas por propiedades y casos límite                          | E2-02                      |
| E6-11 | Capacidad: lectura                       | Capacidad y días libres desde Azure DevOps                      | Coincide con la semilla del simulador                           | E6-10, E4-05               |
| E6-12 | Trabajo asignado                         | Suma del trabajo restante por persona e iteración               | Pruebas con el escenario «capacidad excedida»                   | E4-12                      |
| E6-13 | Trabajo sin estimar                      | Ítems de la iteración sin horas                                 | Cuenta exacta en el escenario                                   | E6-12                      |
| E6-14 | Capacidad cruzada                        | Agregación por persona entre proyectos con la tabla de personas | Una persona en dos proyectos suma una sola capacidad            | E6-11, E6-12               |
| E6-15 | Rutas de capacidad                       | `/capacity` y `/capacity/people`                                | Pruebas de API                                                  | E6-13, E6-14               |
| E6-16 | Pantalla de capacidad por proyecto       | Tabla con balance y aviso de trabajo sin estimar                | Prueba de extremo a extremo                                     | E6-15                      |
| E6-17 | Pantalla de capacidad por persona        | Vista cruzada                                                   | Prueba de extremo a extremo                                     | E6-15                      |
| E6-18 | Editar días libres                       | Formulario que produce un plan `set_capacity`                   | Aplicado y deshecho en el simulador                             | E6-16, E5-06               |
| E6-19 | Conformar: orden y acumulado             | Orden del backlog y suma acumulada                              | Plan de referencia                                              | E4-12, E6-10               |
| E6-20 | Conformar: corte y encaje                | Línea de corte por capacidad libre y encaje por persona         | Pruebas con un sprint que cabe en total y no por persona        | E6-19, E6-14               |
| E6-21 | Conformar: plan                          | Pasos de cambio de iteración de lo seleccionado                 | Plan de referencia estable                                      | E6-20, E5-09               |
| E6-22 | Ruta de conformar                        | `/compose/preview`                                              | Pruebas de API                                                  | E6-21                      |
| E6-23 | Pantalla de conformar                    | Meter y sacar ítems con recálculo                               | Prueba de extremo a extremo                                     | E6-22                      |
| E6-24 | Informe de la épica                      | `docs/acceptance/E6.md`                                         | El validador pasa; aviso de V-05                                | E6-09, E6-17, E6-18, E6-23 |

## E7. Enlace con Jira

Solo para CS Level. Entrega igualación, diccionario, homologación y las dos coherencias. El contenido real del diccionario y de la homologación lo pones tú en H-09; los agentes entregan las pantallas y la lógica. Termina en V-06.

| ID    | Tarea                          | Entregable                                                    | Se verifica con                                               | Depende de                         |
| ----- | ------------------------------ | ------------------------------------------------------------- | ------------------------------------------------------------- | ---------------------------------- |
| E7-01 | Modelo de enlace               | Uno a uno, uno a varios, internos y rotos                     | Pruebas del modelo y del esquema                              | E2-02, E0-22                       |
| E7-02 | Normalización de títulos       | Minúsculas, sin acentos ni palabras vacías                    | Pruebas con veinte títulos                                    | E2-02                              |
| E7-03 | Puntuación de texto            | Trigramas y distancia de edición                              | Pruebas por propiedades: simetría y rango                     | E7-02                              |
| E7-04 | Señales adicionales            | Tipo compatible, fechas y sprint                              | Pruebas por señal                                             | E7-03                              |
| E7-05 | Umbrales y lista corta         | Coincidencia alta, media con tres candidatos, o ninguna       | Plan de referencia con el escenario «parejas dudosas»         | E7-04                              |
| E7-06 | Adjudicación opcional          | Puerto y adaptador nulo                                       | Con el adaptador nulo, la lista corta se devuelve sin cambios | E7-05, E2-01                       |
| E7-07 | Confirmación de parejas        | Escritura del enlace y plan de hipervínculos                  | El enlace persiste y el plan valida                           | E7-01, E5-03                       |
| E7-08 | Rutas de enlaces               | Propuestas, confirmar y marcar interno                        | Pruebas de API                                                | E7-07                              |
| E7-09 | Tarjeta de pareja              | `PairCard` con los dos lados y la coincidencia                | Prueba de componente                                          | E2-11                              |
| E7-10 | Pantalla de igualación         | Propuestas, solo en Jira y solo en Azure DevOps               | Prueba de extremo a extremo                                   | E7-08, E7-09                       |
| E7-11 | Diccionario: modelo            | Significados, estados por lado y si cuenta como hecho         | Un estado repetido en un lado se rechaza                      | E0-20                              |
| E7-12 | Diccionario: traducción        | Estado a significado, por tipo                                | Pruebas con el diccionario de ejemplo                         | E7-11                              |
| E7-13 | Estados sin clasificar         | Detección frente a lo leído de cada sistema                   | El estado extra del simulador aparece como sin clasificar     | E7-12, E4-15                       |
| E7-14 | Rutas del diccionario          | Leer, guardar y leer estados de los sistemas                  | Pruebas de API; guardar hace commit                           | E7-13, E4-03                       |
| E7-15 | Pantalla del diccionario       | Edición por pareja de tipos y aviso de estados sin clasificar | Prueba de extremo a extremo                                   | E7-14                              |
| E7-16 | Homologación: conversores      | Igual, tabla, formato y sin equivalente                       | Una prueba por conversor                                      | E0-21                              |
| E7-17 | Homologación: tablas           | Prioridad, tipos, personas y sprints                          | Pruebas con valores sin correspondencia                       | E7-16                              |
| E7-18 | Campos sin homologar           | Detección frente a los campos leídos                          | El campo personalizado del simulador aparece                  | E7-16, E4-15                       |
| E7-19 | Rutas de homologación          | Leer, guardar y leer campos de los sistemas                   | Pruebas de API                                                | E7-17, E7-18                       |
| E7-20 | Pantalla de homologación       | Tabla de campos y tablas de valores                           | Prueba de extremo a extremo                                   | E7-19                              |
| E7-21 | Coherencia de estados          | Diferencias por pareja y resolución a plan o a pendiente      | Plan de referencia                                            | E7-12, E7-07                       |
| E7-22 | Coherencia de campos           | Deriva de título, prioridad y sprint                          | Plan de referencia                                            | E7-17, E7-07                       |
| E7-23 | Pendientes de Jira             | Lista persistente con cierre automático al cuadrar            | Una entrada resuelta en el simulador desaparece               | E7-21, E0-22                       |
| E7-24 | Rutas de coherencia            | Estados, campos y pendientes                                  | Pruebas de API                                                | E7-22, E7-23                       |
| E7-25 | Pantalla de coherencia         | Diferencias, resolución y lista para copiar                   | Prueba de extremo a extremo                                   | E7-24                              |
| E7-26 | Salud de enlaces               | Ítems borrados, movidos o cambiados de tipo                   | Informe exacto con tres enlaces rotos sembrados               | E7-01                              |
| E7-27 | Prioridad de Jira al conformar | En CS Level, el orden de E6-19 usa la prioridad homologada    | Plan de referencia de conformar para CS Level                 | E7-17, E6-19                       |
| E7-28 | Informe de la épica            | `docs/acceptance/E7.md`                                       | El validador pasa; aviso de V-06                              | E7-10, E7-15, E7-20, E7-25 a E7-27 |

## E8. Nuevos ítems y estimación

Propone tareas hijas con horas justificadas y crea ítems a partir de incidencias de Jira. El modelo queda detrás de un puerto con adaptador nulo. Termina en V-07.

| ID    | Tarea                        | Entregable                                                   | Se verifica con                                    | Depende de          |
| ----- | ---------------------------- | ------------------------------------------------------------ | -------------------------------------------------- | ------------------- |
| E8-01 | Búsqueda de tareas parecidas | Tareas cerradas del mismo proyecto en una ventana de sprints | Devuelve las referencias sembradas en el simulador | E7-03, E4-08        |
| E8-02 | Estimador                    | Mediana, mínimo de dos referencias y marca «sin apoyo»       | Pruebas de casos límite                            | E8-01               |
| E8-03 | Propuesta por plantilla      | Tareas tipo por clase de ítem, sin modelo                    | Un PBI y un bug producen sus listas esperadas      | E2-02               |
| E8-04 | Puerto del modelo            | Adaptador nulo y anotación de lo que se enviaría             | Con el adaptador nulo no sale ninguna petición     | E2-01               |
| E8-05 | Ítem nuevo desde Jira        | Conversión por homologación y enlace al nacer                | El ítem creado en el simulador queda enlazado      | E7-16, E7-07        |
| E8-06 | Plan de creación             | Pasos `create_item` y `add_relation` con asignado del padre  | Plan de referencia estable                         | E8-02, E8-03, E5-04 |
| E8-07 | Ruta de propuesta            | `/tasks/propose`                                             | Pruebas de API                                     | E8-06               |
| E8-08 | Pantalla de nuevos ítems     | Padre, tareas, edición de horas y total frente al padre      | Prueba de extremo a extremo                        | E8-07               |
| E8-09 | Informe de la épica          | `docs/acceptance/E8.md`                                      | El validador pasa; aviso de V-07                   | E8-05, E8-08        |

## E9. Delivery y correo

Reconstruye el contenido de una delivery, detecta lo que le falta y redacta el aviso. Termina en V-08. La planificación de I2 queda como una tarea bloqueada.

| ID    | Tarea                    | Entregable                                                                    | Se verifica con                                       | Depende de   |
| ----- | ------------------------ | ----------------------------------------------------------------------------- | ----------------------------------------------------- | ------------ |
| E9-01 | Auditoría de despliegue  | Ítems fusionados en la rama de SBX que no figuran como desplegados            | Informe exacto con el escenario «delivery incompleta» | E4-12, E1-12 |
| E9-02 | Contenido de la delivery | Hijas y relacionadas del ítem Delivery, y faltantes                           | Plan de referencia                                    | E9-01        |
| E9-03 | Plan a Deployed          | Pasos de cambio de estado y de relación añadida                               | Aplicado en el simulador con validación de transición | E9-02, E5-12 |
| E9-04 | Plantillas de correo     | Cuatro plantillas: cliente y equipo, español e inglés                         | Pruebas de instantánea                                | E0-25        |
| E9-05 | Generador del correo     | Agrupa por tipo y excluye lo interno y lo que sigue en curso                  | El texto del escenario coincide con su instantánea    | E9-02, E9-04 |
| E9-06 | Rutas de delivery        | Listar, detallar y generar correo                                             | Pruebas de API                                        | E9-03, E9-05 |
| E9-07 | Pantalla de delivery     | Tabla, borrador, copiar y abrir en el correo                                  | Prueba de extremo a extremo                           | E9-06        |
| E9-08 | Informe de la épica      | `docs/acceptance/E9.md`                                                       | El validador pasa; aviso de V-08                      | E9-07        |
| E9-09 | Planificación de I2      | Especificación a partir del ejemplo de la PMO, y su desglose en tareas nuevas | El validador de especificaciones pasa                 | H-10         |

## E10. Endurecimiento y empaquetado

Cierra los estados de error, protege la sesión y convierte la aplicación en algo que se abre sin terminal. Termina en V-09.

| ID     | Tarea                             | Entregable                                                   | Se verifica con                                                      | Depende de      |
| ------ | --------------------------------- | ------------------------------------------------------------ | -------------------------------------------------------------------- | --------------- |
| E10-01 | Auditoría de estados por pantalla | Prueba que recorre las 13 rutas en sus seis estados          | Ninguna ruta queda en blanco ante un fallo provocado                 | E9-07           |
| E10-02 | Bloqueo por inactividad           | Bloqueo de la interfaz y nuevo inicio de sesión              | Prueba de extremo a extremo con un tiempo corto                      | E3-17           |
| E10-03 | Logs                              | Rotación y redacción                                         | Búsqueda de tokens y datos de la semilla en los logs: sin resultados | E4-05           |
| E10-04 | Copia de la carpeta de trabajo    | Orden de copia y de restauración                             | Restaurar en otro directorio valida contra los esquemas              | E4-03           |
| E10-05 | Un solo proceso                   | La API sirve la interfaz compilada                           | Una sola orden levanta todo                                          | E2-07, E2-03    |
| E10-06 | Lanzador                          | Orden `consola-pm` que arranca y abre el navegador           | Prueba de humo                                                       | E10-05          |
| E10-07 | Binario del núcleo                | Empaquetado con PyInstaller                                  | El binario arranca y responde en su ruta de salud                    | E10-05          |
| E10-08 | Envoltorio de escritorio          | Tauri con el binario adjunto, arranque y parada              | Al cerrar la ventana no queda ningún proceso                         | E10-07          |
| E10-09 | Firma y notarización              | Guion de firma para macOS                                    | El guion pasa su comprobación en seco; la firma real requiere H-11   | E10-08          |
| E10-10 | Informe final                     | `docs/acceptance/E10.md` y resumen de las nueve validaciones | El validador pasa; aviso de V-09                                     | E10-01 a E10-09 |
