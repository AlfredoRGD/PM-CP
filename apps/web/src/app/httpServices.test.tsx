import { render, screen, waitFor, within } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { createMemoryRouter, RouterProvider } from 'react-router';
import openapi from '../../../../docs/api/openapi.json';
import { ROUTES } from '../shared/ui/routes';
import { Providers } from './App';
import { API_OPERATIONS } from './contract';
import { chooseServices } from './composition';
import { createHttpServices } from './httpServices';
import { routes } from './routes';

const BASE = 'http://127.0.0.1:8765';
const ENTRA = { tenantId: 't', clientId: 'c' };
const DICTIONARY = { pairKind: 'bug-bug', meanings: [], unclassified: [] } as const;
const PLAN_REQUEST = { operation: 'capacity', project: 'i2', params: {} } as const;
const ROLLOVER = {
  project: 'i2',
  mode: 'rollover',
  sourceSprintId: 's25',
  carryStates: ['New', 'Committed'],
  exceptions: [5132],
} as const;
const SESSION = {
  displayName: 'Persona A',
  initials: 'PA',
  organization: 'airpricing',
  secondFactorDone: true,
};

/** Operation id for a request, matching literal paths before templated ones (/plans/latest). */
function operationFor(method: string, url: string): string {
  const path = new URL(url).pathname;
  const candidates = Object.entries(openapi.paths)
    .filter(([template]) => new RegExp(`^${template.replace(/\{[^/]+\}/g, '[^/]+')}$`).test(path))
    .sort(([a], [b]) => (a.match(/\{/g)?.length ?? 0) - (b.match(/\{/g)?.length ?? 0));
  const operations = candidates[0]?.[1] as Record<string, { operationId: string }> | undefined;
  return operations?.[method.toLowerCase()]?.operationId ?? `undocumented ${method} ${path}`;
}

describe('REQ-API-005 HTTP adapters use the documented operations', () => {
  it('REQ-API-005 every port method calls its own operation of the contract document', async () => {
    let last = '';
    const fetchFn: typeof fetch = async (input, init) => {
      last = operationFor(init?.method ?? 'GET', String(input));
      return new Response('{}', { status: 200 });
    };
    const s = createHttpServices(BASE, fetchFn);
    const calls: [string, () => Promise<unknown>][] = [
      ['access.current', () => s.session.current()],
      ['access.signIn', () => s.session.signIn()],
      ['access.signOut', () => s.session.signOut()],
      ['access.list', () => s.connections.list()],
      ['access.check', () => s.connections.check('ado-airpricing')],
      ['access.saveJiraToken', () => s.connections.saveJiraToken('pasted-value')],
      ['access.saveEntraIds', () => s.connections.saveEntraIds('airpricing', ENTRA)],
      ['portfolio.listProjects', () => s.portfolio.listProjects()],
      ['jira-link.matching', () => s.jiraLink.matching()],
      ['jira-link.linkedPairs', () => s.jiraLink.linkedPairs('all-open')],
      ['jira-link.dictionary', () => s.jiraLink.dictionary('bug-bug')],
      ['jira-link.saveDictionary', () => s.jiraLink.saveDictionary(DICTIONARY)],
      ['jira-link.fieldMap', () => s.jiraLink.fieldMap()],
      ['sprint.sprints', () => s.sprint.sprints('i2')],
      ['sprint.rolloverPreview', () => s.sprint.rolloverPreview(ROLLOVER)],
      ['sprint.capacity', () => s.sprint.capacity('i2', 's26')],
      ['sprint.composeInput', () => s.sprint.composeInput('i2')],
      ['sprint.parents', () => s.sprint.parents('i2')],
      ['sprint.proposeTasks', () => s.sprint.proposeTasks(5132)],
      ['delivery.deliveries', () => s.delivery.deliveries('CS Level')],
      ['delivery.items', () => s.delivery.items('d-r12')],
      ['change-plan.request', () => s.changePlan.request(PLAN_REQUEST)],
      ['change-plan.get', () => s.changePlan.get('p1')],
      ['change-plan.latest', () => s.changePlan.latest()],
      ['change-plan.runCanary', () => s.changePlan.runCanary('p1')],
      ['change-plan.applyRest', () => s.changePlan.applyRest('p1')],
      ['change-plan.discard', () => s.changePlan.discard('p1')],
      ['change-plan.audit', () => s.changePlan.audit()],
    ];
    const mismatches: string[] = [];
    for (const [expected, call] of calls) {
      await call();
      if (last !== expected) mismatches.push(`${expected} called ${last}`);
    }
    expect(mismatches).toEqual([]);
    expect(calls.map(([id]) => id).sort()).toEqual([...API_OPERATIONS].sort());
  });

  it('REQ-API-005 a 401 from the API tells the session it has expired', async () => {
    const s = createHttpServices(BASE, async () => new Response('', { status: 401 }));
    const expired = vi.fn();
    s.session.onExpired(expired);
    await expect(s.portfolio.listProjects()).rejects.toThrow('La API local respondió 401.');
    expect(expired).toHaveBeenCalledTimes(1);
  });
});

function renderChosen(apiUrl: string | undefined, fetchFn: typeof fetch) {
  const { services, mode } = chooseServices(apiUrl, '?sesion=1', { fetchFn });
  const router = createMemoryRouter(routes, { initialEntries: [ROUTES.home] });
  render(
    <Providers services={services} mode={mode}>
      <RouterProvider router={router} />
    </Providers>,
  );
  return router;
}

/** The API answers the session and nothing else: the shell is on screen, every read fails. */
const onlySession: typeof fetch = async (input) =>
  new URL(String(input)).pathname === '/session'
    ? new Response(JSON.stringify(SESSION), { status: 200 })
    : Promise.reject(new TypeError('Failed to fetch'));

describe('REQ-API-005 with the API down the console never falls back to example data', () => {
  it('REQ-API-005 a screen shows the error with Reintentar and no demo notice', async () => {
    const fetchFn = vi.fn<typeof fetch>(onlySession);
    renderChosen(BASE, fetchFn);
    const alert = await screen.findByTestId('error-banner', {}, { timeout: 4000 });
    expect(alert).toHaveTextContent('La API local no responde.');
    expect(screen.getByRole('navigation')).toBeInTheDocument();
    expect(screen.queryByTestId('demo-banner')).not.toBeInTheDocument();
    const calls = fetchFn.mock.calls.length;
    await userEvent.click(within(alert).getByRole('button', { name: 'Reintentar' }));
    await waitFor(() => expect(fetchFn.mock.calls.length).toBeGreaterThan(calls));
  });

  it('REQ-API-005 an unreadable session is an error to retry, not a sign-out', async () => {
    const down = vi.fn<typeof fetch>(() => Promise.reject(new TypeError('Failed to fetch')));
    const router = renderChosen(BASE, down);
    const alert = await screen.findByRole('alert', {}, { timeout: 4000 });
    expect(alert).toHaveTextContent('La API local no responde.');
    expect(router.state.location.pathname).toBe(ROUTES.home);
  });

  it('REQ-API-005 without an API URL the console runs on example data with the demo notice', async () => {
    const fetchFn = vi.fn<typeof fetch>();
    renderChosen(undefined, fetchFn);
    expect(await screen.findByTestId('demo-banner')).toBeInTheDocument();
    expect(fetchFn).not.toHaveBeenCalled();
  });
});
