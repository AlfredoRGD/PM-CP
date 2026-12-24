import { act, render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { createMemoryRouter, RouterProvider } from 'react-router';
import { Providers } from '../../app/App';
import { chooseServices } from '../../app/composition';
import { routes } from '../../app/routes';
import { ROUTES } from '../../shared/ui/routes';

const BASE = 'http://127.0.0.1:8765';
const OPENED_VALUE = 'sesion-de-ejemplo';
const SESSION = {
  displayName: 'Persona A',
  initials: 'PA',
  organization: 'Org de ejemplo',
  secondFactorDone: true,
};
const CANCELLED = 'Has cancelado el inicio de sesión en el navegador.';
const TIMED_OUT = 'El navegador no respondió a tiempo.';
const json = (status: number, body: unknown) => new Response(JSON.stringify(body), { status });

/** The API without a session until sign-in; then POST /session answers `signIn`. */
function fakeApi(signIn: () => Response) {
  const state = { open: false };
  const fetchFn = vi.fn<typeof fetch>(async (input, init) => {
    const path = new URL(String(input)).pathname;
    const method = init?.method ?? 'GET';
    if (path === '/session' && method === 'POST') {
      const answer = signIn();
      state.open = answer.ok;
      return answer;
    }
    if (!state.open) return json(401, { error: 'unauthenticated' });
    if (path === '/session') return json(200, SESSION);
    return path === '/connections' ? json(200, []) : json(501, { error: 'not_implemented' });
  });
  return Object.assign(fetchFn, { expire: () => (state.open = false) });
}

function renderAt(path: string, fetchFn: typeof fetch) {
  const { services, mode } = chooseServices(BASE, '', { fetchFn });
  const router = createMemoryRouter(routes, { initialEntries: [path] });
  render(
    <Providers services={services} mode={mode}>
      <RouterProvider router={router} />
    </Providers>,
  );
  return { router, services };
}

async function startSignIn() {
  await userEvent.click(
    await screen.findByRole('button', { name: 'Continuar con Microsoft' }, { timeout: 4000 }),
  );
}

describe('REQ-AUT-014 real sign-in through the API: each outcome has its own message', () => {
  it('REQ-AUT-014 a cancelled sign-in says it was cancelled', async () => {
    renderAt(
      ROUTES.login,
      fakeApi(() => json(409, { error: 'sign_in_cancelled' })),
    );
    await startSignIn();
    expect(await screen.findByRole('alert')).toHaveTextContent(CANCELLED);
  });

  it('REQ-AUT-014 a timed-out sign-in says the browser did not answer in time', async () => {
    renderAt(
      ROUTES.login,
      fakeApi(() => json(504, { error: 'sign_in_timeout' })),
    );
    await startSignIn();
    const alert = await screen.findByRole('alert');
    expect(alert).toHaveTextContent(TIMED_OUT);
    expect(alert).not.toHaveTextContent(CANCELLED);
  });

  it('REQ-AUT-014 a successful sign-in enters the console', async () => {
    const { router } = renderAt(
      ROUTES.login,
      fakeApi(() => json(200, { ...SESSION, sessionToken: OPENED_VALUE })),
    );
    await startSignIn();
    await vi.waitFor(() => expect(router.state.location.pathname).toBe(ROUTES.home));
    expect(screen.queryByRole('alert')).not.toBeInTheDocument();
  });
});

const OPENED = () => json(200, { ...SESSION, sessionToken: OPENED_VALUE });

/** Signs in, then the session expires and the connections screen gets a 401. */
async function expireOnConnections(nextSignIn: { answer: () => Response }) {
  const api = fakeApi(() => nextSignIn.answer());
  const { router } = renderAt(ROUTES.login, api);
  await startSignIn();
  await vi.waitFor(() => expect(router.state.location.pathname).toBe(ROUTES.home));
  api.expire();
  await act(() => router.navigate(ROUTES.connections));
  await screen.findByRole('alertdialog', { name: 'Tu sesión ha caducado' }, { timeout: 4000 });
  return router;
}

describe('REQ-AUT-015 an expiry answered by the API is resolved over the same screen', () => {
  it('REQ-AUT-015 signing in again closes the dialog and keeps the screen', async () => {
    const router = await expireOnConnections({ answer: OPENED });
    await userEvent.click(screen.getByRole('button', { name: 'Volver a entrar' }));
    await vi.waitFor(() => expect(screen.queryByRole('alertdialog')).not.toBeInTheDocument(), {
      timeout: 2000,
    });
    expect(router.state.location.pathname).toBe(ROUTES.connections);
  });

  it('REQ-AUT-015 a cancelled sign-in in the dialog says so and keeps the dialog open', async () => {
    const next = { answer: OPENED };
    const router = await expireOnConnections(next);
    next.answer = () => json(409, { error: 'sign_in_cancelled' });
    await userEvent.click(screen.getByRole('button', { name: 'Volver a entrar' }));
    expect(await screen.findByText(CANCELLED)).toBeInTheDocument();
    expect(screen.getByRole('alertdialog', { name: 'Tu sesión ha caducado' })).toBeVisible();
    expect(router.state.location.pathname).toBe(ROUTES.connections);
  });
});
