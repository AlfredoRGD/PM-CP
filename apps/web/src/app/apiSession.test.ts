import { createHttpServices } from './httpServices';

const BASE = 'http://127.0.0.1:8100';
const SESSION = {
  displayName: 'Usuario de demostración',
  initials: 'UD',
  organization: 'Airplane Solutions',
  secondFactorDone: true,
};
const OPENED_VALUE = 'session-value-1';
const OPENED = { ...SESSION, sessionToken: OPENED_VALUE };

function json(body: unknown, status = 200): Response {
  return new Response(JSON.stringify(body), { status });
}

describe('REQ-API-013 the console signs in through the local API', () => {
  it('REQ-API-013 sign-in keeps the session token out of the session and sends it afterwards', async () => {
    const seen: (string | null)[] = [];
    const fetchFn: typeof fetch = async (input, init) => {
      seen.push(new Headers(init?.headers).get('Authorization'));
      return String(input).endsWith('/session') && init?.method === 'POST'
        ? json(OPENED)
        : json([]);
    };
    const s = createHttpServices(BASE, fetchFn);
    expect(await s.session.signIn()).toEqual(SESSION);
    await s.portfolio.listProjects();
    expect(seen).toEqual([null, 'Bearer session-value-1']);
  });

  it('REQ-API-013 sign-out stops sending the token', async () => {
    const seen: (string | null)[] = [];
    const fetchFn: typeof fetch = async (_input, init) => {
      seen.push(new Headers(init?.headers).get('Authorization'));
      return init?.method === 'POST' ? json(OPENED) : json({});
    };
    const s = createHttpServices(BASE, fetchFn);
    await s.session.signIn();
    await s.session.signOut();
    await s.session.current();
    expect(seen).toEqual([null, 'Bearer session-value-1', null]);
  });

  it('REQ-API-013 a 401 on the current session means there is no session yet', async () => {
    const s = createHttpServices(BASE, async () => json({ error: 'unauthenticated' }, 401));
    expect(await s.session.current()).toBeNull();
  });

  it('REQ-API-013 an operation not implemented says so and names itself', async () => {
    const body = { error: 'not_implemented', operation: 'sprint.sprints' };
    const s = createHttpServices(BASE, async () => json(body, 501));
    await expect(s.sprint.sprints('i2')).rejects.toThrow(
      'La API local aún no implementa esta operación (sprint.sprints).',
    );
  });
});
