// Computes the functional state of every screen and API operation from repo sources
// (SPEC-STA-1). Pure: callers pass the already-read sources.

const ESTADOS = { COMPLETO: 'Completo', PARCIAL: 'Parcial', PENDIENTE: 'Pendiente' };

export function parseRoutes(routesTs) {
  const block = /export const ROUTES = \{([\s\S]*?)\} as const/.exec(routesTs)?.[1] ?? '';
  const paths = [...block.matchAll(/(\w+):\s*'([^']+)'/g)].map((m) => [m[1], m[2]]);
  const labels = new Map(
    [...routesTs.matchAll(/label: '([^']+)', to: ROUTES\.(\w+)/g)].map((m) => [m[2], m[1]]),
  );
  return paths.map(([key, path]) => ({ key, path, titulo: labels.get(key) ?? null }));
}

export function parseBoards(screensTs) {
  return new Map(
    [...screensTs.matchAll(/board: '(\w+)',\s*path: '([^']+)'/g)].map((m) => [m[2], m[1]]),
  );
}

export function parseReserved(reservedPy) {
  const block = /RESERVED_OPERATIONS = \(([\s\S]*?)\n\)/.exec(reservedPy)?.[1] ?? '';
  return [...block.matchAll(/\("(\w+)", "([^"]+)", "([^"]+)"\)/g)].map((m) => m[3]);
}

export function parseOperations(openapi) {
  return Object.entries(openapi.paths).flatMap(([path, methods]) =>
    Object.entries(methods).map(([method, op]) => ({
      id: op.operationId,
      metodo: method.toUpperCase(),
      ruta: path,
    })),
  );
}

export function requirementsInTests(testSources) {
  const found = new Set();
  for (const text of testSources) {
    for (const line of text.split('\n')) {
      if (!/\b(describe|it|test)\(/.test(line)) continue;
      for (const m of line.matchAll(/REQ-[A-Z]+-\d+/g)) found.add(m[0]);
    }
  }
  return found;
}

export function operationState({ implemented, validated }) {
  if (!implemented) return ESTADOS.PENDIENTE;
  return validated ? ESTADOS.COMPLETO : ESTADOS.PARCIAL;
}

export function screenState({ hasDemoTests, operationStates, validated }) {
  if (!hasDemoTests) return ESTADOS.PENDIENTE;
  const allComplete = operationStates.every((s) => s === ESTADOS.COMPLETO);
  return allComplete && validated ? ESTADOS.COMPLETO : ESTADOS.PARCIAL;
}

function missing(label, expected, actual, problems) {
  for (const item of expected) if (!actual.has(item)) problems.push(`${label}: ${item}`);
}

// REQ-STA-004: every route, operation and V-xx must be mapped; nothing mapped may be unknown.
export function checkConsistency({ routes, operations, mapa, validaciones, fileExists }) {
  const problems = [];
  const routeKeys = new Set(routes.map((r) => r.key));
  const opIds = new Set(operations.map((o) => o.id));
  const mapped = new Map();
  for (const [key, e] of Object.entries(mapa)) {
    if (!routeKeys.has(key)) problems.push(`pantalla en el mapa que no existe: ${key}`);
    if (!(e.v in validaciones)) problems.push(`validación desconocida ${e.v} en ${key}`);
    for (const op of e.operaciones) {
      if (!opIds.has(op)) problems.push(`operación en el mapa que no existe: ${op}`);
      if (mapped.has(op)) problems.push(`operación en dos pantallas: ${op}`);
      mapped.set(op, key);
    }
    for (const f of e.informes) if (!fileExists(f)) problems.push(`informe que no existe: ${f}`);
  }
  missing('pantalla sin entrada en el mapa', routeKeys, new Set(Object.keys(mapa)), problems);
  missing('operación sin pantalla en el mapa', opIds, new Set(mapped.keys()), problems);
  return { problems, mapped };
}

export function buildModel(src) {
  const routes = parseRoutes(src.routesTs);
  const operations = parseOperations(src.openapi);
  const boards = parseBoards(src.screensTs);
  const reserved = new Set(parseReserved(src.reservedPy));
  const validaciones = Object.fromEntries(
    Object.entries(src.validaciones).filter(([k]) => k.startsWith('V-')),
  );
  const { problems, mapped } = checkConsistency({
    routes,
    operations,
    mapa: src.mapa,
    validaciones,
    fileExists: src.fileExists,
  });
  for (const id of reserved)
    if (!operations.some((o) => o.id === id))
      problems.push(`reservada y fuera del contrato: ${id}`);
  if (problems.length > 0)
    throw new Error(`Mapa de estado incoherente:\n- ${problems.join('\n- ')}`);

  const tested = requirementsInTests(src.testSources);
  const isValidated = (v) => validaciones[v].estado === 'validada';
  const ops = operations.map((o) => {
    const pantalla = mapped.get(o.id);
    const v = src.mapa[pantalla].v;
    const implementada = !reserved.has(o.id);
    return {
      ...o,
      pantalla,
      v,
      implementada,
      estado: operationState({ implemented: implementada, validated: isValidated(v) }),
    };
  });
  const pantallas = routes.map((r) => {
    const e = src.mapa[r.key];
    const probados = e.req.filter((q) => tested.has(q));
    const estados = ops.filter((o) => o.pantalla === r.key).map((o) => o.estado);
    return {
      ...r,
      titulo: r.titulo ?? e.titulo,
      epica: e.epica,
      v: e.v,
      informes: e.informes,
      req: e.req,
      reqProbados: probados.length,
      tablero: boards.get(r.path) ?? null,
      estado: screenState({
        hasDemoTests: probados.length === e.req.length,
        operationStates: estados,
        validated: isValidated(e.v),
      }),
    };
  });
  return { pantallas, operaciones: ops, validaciones };
}
