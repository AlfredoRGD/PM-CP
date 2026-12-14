import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { describe, it } from 'node:test';
import { URL } from 'node:url';
import { buildModel, operationState, screenState } from './build.mjs';
import { generate } from './cli.mjs';
import { renderHtml } from './render.mjs';

const routesTs = `export const ROUTES = {
  login: '/login',
  home: '/',
} as const;
{ label: 'Inicio', to: ROUTES.home }`;
const screensTs = `{ board: 'Main', path: '/login', x: 1 }, { board: 'Panel', path: '/', x: 1 }`;
const openapi = {
  paths: {
    '/a': { get: { operationId: 'a.one' } },
    '/b': { get: { operationId: 'b.two' } },
  },
};
const reservedPy = `RESERVED_OPERATIONS = (\n    ("GET", "/b", "b.two"),\n)\n`;
const mapa = {
  login: {
    titulo: 'Entrar',
    epica: 'E2',
    v: 'V-01',
    informes: ['r.md'],
    req: ['REQ-X-1'],
    operaciones: ['a.one'],
  },
  home: { epica: 'E2', v: 'V-02', informes: ['r.md'], req: ['REQ-X-2'], operaciones: ['b.two'] },
};
const validaciones = (estado) => ({
  'V-01': { estado, por: 'Alfred', fecha: '2026-01-01', que: 'uno' },
  'V-02': { estado: 'pendiente', por: null, fecha: null, que: 'dos' },
});
const base = (over = {}) => ({
  routesTs,
  screensTs,
  openapi,
  reservedPy,
  mapa,
  validaciones: validaciones('pendiente'),
  testSources: ["describe('REQ-X-1 uno', () => {});\nit('REQ-X-2 dos', () => {});"],
  fileExists: () => true,
  ...over,
});

describe('REQ-STA-002 implemented comes from the reserved list', () => {
  it('REQ-STA-002 an operation outside the reserved list is implemented', () => {
    const ops = buildModel(base()).operaciones;
    assert.deepEqual(
      ops.map((o) => [o.id, o.implementada]),
      [
        ['a.one', true],
        ['b.two', false],
      ],
    );
  });
  it('REQ-STA-002 a newly reserved operation is Pendiente with no status edit', () => {
    const reserved = `RESERVED_OPERATIONS = (\n    ("GET", "/a", "a.one"),\n    ("GET", "/b", "b.two"),\n)\n`;
    const ops = buildModel(base({ reservedPy: reserved })).operaciones;
    assert.ok(ops.every((o) => o.estado === 'Pendiente'));
  });
});

describe('REQ-STA-003 state rules', () => {
  it('REQ-STA-003 operation: Pendiente, Parcial, Completo', () => {
    assert.equal(operationState({ implemented: false, validated: true }), 'Pendiente');
    assert.equal(operationState({ implemented: true, validated: false }), 'Parcial');
    assert.equal(operationState({ implemented: true, validated: true }), 'Completo');
  });
  it('REQ-STA-003 screen: no demo tests is Pendiente; complete needs ops and V', () => {
    assert.equal(
      screenState({ hasDemoTests: false, operationStates: [], validated: true }),
      'Pendiente',
    );
    assert.equal(
      screenState({ hasDemoTests: true, operationStates: ['Completo'], validated: false }),
      'Parcial',
    );
    assert.equal(
      screenState({ hasDemoTests: true, operationStates: ['Parcial'], validated: true }),
      'Parcial',
    );
    assert.equal(
      screenState({ hasDemoTests: true, operationStates: ['Completo'], validated: true }),
      'Completo',
    );
  });
  it('REQ-STA-003 a validated V-xx completes an implemented operation only', () => {
    const ops = buildModel(base({ validaciones: validaciones('validada') })).operaciones;
    assert.deepEqual(
      ops.map((o) => o.estado),
      ['Completo', 'Pendiente'],
    );
  });
});

describe('REQ-STA-004 the generator fails on unmapped items', () => {
  it('REQ-STA-004 a route missing from the map is named', () => {
    const sinHome = { login: mapa.login };
    assert.throws(
      () => buildModel(base({ mapa: sinHome })),
      /pantalla sin entrada en el mapa: home/,
    );
  });
  it('REQ-STA-004 an operation missing from the map is named', () => {
    const m = { ...mapa, home: { ...mapa.home, operaciones: [] } };
    assert.throws(() => buildModel(base({ mapa: m })), /operación sin pantalla en el mapa: b\.two/);
  });
  it('REQ-STA-004 an unknown V-xx and a missing report are named', () => {
    const m = { ...mapa, home: { ...mapa.home, v: 'V-99' } };
    assert.throws(() => buildModel(base({ mapa: m })), /V-99/);
    assert.throws(
      () => buildModel(base({ fileExists: () => false })),
      /informe que no existe: r\.md/,
    );
  });
});

describe('REQ-STA-005 demo tests per screen', () => {
  it('REQ-STA-005 a screen whose REQ has no test is Pendiente and says so', () => {
    const model = buildModel(base({ testSources: ["it('REQ-X-1 uno', () => {});"] }));
    assert.equal(model.pantallas[1].estado, 'Pendiente');
    assert.match(renderHtml(model), /sin pruebas de demo \(0\/1\)/);
    assert.equal(model.pantallas[0].tablero, 'Main');
  });
});

describe('REQ-STA-001 REQ-STA-007 the page', () => {
  it('REQ-STA-001 the real repo yields 13 screens and 28 operations', async () => {
    const html = await generate();
    assert.equal(html.match(/data-pantalla=/g).length, 13);
    assert.equal(html.match(/data-operacion=/g).length, 28);
  });
  it('REQ-STA-007 is self-contained, in Spanish, with legend and summary', async () => {
    const html = await generate();
    assert.doesNotMatch(html, /<script|https?:\/\//);
    assert.match(html, /lang="es"/);
    assert.match(html, /Qué significa cada estado/);
    assert.match(html, /Pantallas \(13\)/);
  });
});

describe('REQ-STA-006 the committed page is current', () => {
  it('REQ-STA-006 docs/status/estado.html equals the generator output', async () => {
    const committed = readFileSync(
      new URL('../../docs/status/estado.html', import.meta.url),
      'utf8',
    );
    assert.equal(committed, await generate());
  });
});

describe('REQ-STA-008 the register is only read', () => {
  it('REQ-STA-008 generating leaves the register byte-identical', async () => {
    const url = new URL('../../docs/status/validaciones.json', import.meta.url);
    const before = readFileSync(url);
    await generate();
    assert.deepEqual(readFileSync(url), before);
  });
});
