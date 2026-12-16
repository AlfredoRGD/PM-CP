import { render, screen, waitFor, within } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { createMemoryRouter, RouterProvider } from 'react-router';
import { Providers } from '../../app/App';
import { chooseServices } from '../../app/composition';
import { routes } from '../../app/routes';
import { ROUTES } from '../../shared/ui/routes';

const BASE = 'http://127.0.0.1:8765';
const SESSION = {
  displayName: 'Persona A',
  initials: 'PA',
  organization: 'org-a-ejemplo',
  secondFactorDone: false,
};
/** What the local API answers for an unchecked organisation (adopm_api.connections). */
const UNVERIFIED = {
  id: 'ado-org-a-ejemplo',
  system: 'Azure DevOps',
  scope: 'Organización org-a-ejemplo',
  projects: [],
  accessMethod: 'Token de Microsoft Entra',
  accessDetail: 'Sale de tu sesión',
  permission: 'Lectura',
  permissionDetail: 'Escritura solo al aplicar un plan',
  status: 'unverified',
  renewable: false,
} as const;
const NO_CREDENTIAL = 'no hay credencial para comprobar esta conexión';

type Answer = { status: number; body: unknown };

function fakeApi(check: Answer) {
  return vi.fn<typeof fetch>(async (input, init) => {
    const path = new URL(String(input)).pathname;
    const method = init?.method ?? 'GET';
    const answer: Answer =
      path === '/session'
        ? { status: 200, body: SESSION }
        : path === '/connections'
          ? { status: 200, body: [UNVERIFIED] }
          : method === 'POST' && path === `/connections/${UNVERIFIED.id}/check`
            ? check
            : { status: 501, body: { error: 'not_implemented' } };
    return new Response(JSON.stringify(answer.body), { status: answer.status });
  });
}

function renderConnections(fetchFn: typeof fetch) {
  const { services, mode } = chooseServices(BASE, '', { fetchFn });
  const router = createMemoryRouter(routes, { initialEntries: [ROUTES.connections] });
  render(
    <Providers services={services} mode={mode}>
      <RouterProvider router={router} />
    </Providers>,
  );
}

async function row() {
  return screen.findByTestId(`connection-${UNVERIFIED.id}`, {}, { timeout: 4000 });
}

describe('REQ-AUT-012 the connections screen reads access.list and access.check from the API', () => {
  it('REQ-AUT-012 lists the connections the API answers, unverified until checked', async () => {
    renderConnections(fakeApi({ status: 200, body: UNVERIFIED }));
    const line = await row();
    expect(within(line).getByText('Organización org-a-ejemplo')).toBeInTheDocument();
    expect(within(line).getByText('Por verificar')).toBeInTheDocument();
    expect(screen.queryByTestId('demo-banner')).not.toBeInTheDocument();
  });

  it('REQ-AUT-012 «Probar» posts access.check and shows the status it answers', async () => {
    const fetchFn = fakeApi({ status: 200, body: { ...UNVERIFIED, status: 'connected' } });
    renderConnections(fetchFn);
    await userEvent.click(within(await row()).getByRole('button', { name: 'Probar' }));
    await waitFor(() =>
      expect(
        within(screen.getByTestId(`connection-${UNVERIFIED.id}`)).getByText('Conectado'),
      ).toBeInTheDocument(),
    );
    const posts = fetchFn.mock.calls.filter(([, init]) => init?.method === 'POST');
    expect(posts.map(([url]) => new URL(String(url)).pathname)).toEqual([
      `/connections/${UNVERIFIED.id}/check`,
    ]);
    expect(posts[0]?.[1]?.body ?? null).toBeNull();
  });

  it('REQ-AUT-012 a check without credential shows the reason the API gives', async () => {
    renderConnections(fakeApi({ status: 200, body: { ...UNVERIFIED, reason: NO_CREDENTIAL } }));
    await userEvent.click(within(await row()).getByRole('button', { name: 'Probar' }));
    expect(await screen.findByText(NO_CREDENTIAL)).toBeInTheDocument();
  });
});
