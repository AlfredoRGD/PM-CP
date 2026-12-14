import { screen, waitFor, within } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { renderApp } from '../test/renderApp';
import { NAVIGATION, ROUTES } from '../shared/ui/routes';

describe('REQ-UI-001 application shell', () => {
  it('REQ-UI-001 shows the grouped menu with every screen and marks the active one', async () => {
    renderApp(ROUTES.capacity);
    const nav = await screen.findByRole('navigation', { name: 'Secciones' });
    const links = within(nav).getAllByRole('link');
    const expected = NAVIGATION.flatMap((g) => g.entries.map((e) => e.label));
    expect(links.map((l) => l.textContent)).toEqual(expected);
    expect(expected).toHaveLength(12);
    expect(within(nav).getByRole('link', { name: 'Capacidad' })).toHaveAttribute(
      'aria-current',
      'page',
    );
  });
});

describe('REQ-UI-002 demo mode is always visible', () => {
  it('REQ-UI-002 every screen shows the demo banner', async () => {
    for (const path of [ROUTES.home, ROUTES.plans, ROUTES.delivery]) {
      const { unmount } = renderApp(path);
      expect(await screen.findByTestId('demo-banner')).toHaveTextContent('Modo demostración');
      unmount();
    }
  });
});

describe('REQ-UI-003 session', () => {
  it('REQ-UI-003 without a session any screen redirects to the login', async () => {
    renderApp(ROUTES.delivery, { signedIn: false });
    expect(
      await screen.findByRole('button', { name: 'Continuar con Microsoft' }),
    ).toBeInTheDocument();
  });
  it('REQ-UI-003 signing in leads to the home screen', async () => {
    renderApp(ROUTES.login, { signedIn: false });
    await userEvent.click(await screen.findByRole('button', { name: 'Continuar con Microsoft' }));
    expect(
      await screen.findByRole('heading', { name: 'Tus cuatro proyectos' }, { timeout: 2000 }),
    ).toBeInTheDocument();
  });
});

describe('REQ-UI-005 home', () => {
  it('REQ-UI-005 lists the four projects and only CS Level has Jira', async () => {
    renderApp(ROUTES.home);
    const table = await screen.findByRole('table', { name: 'Proyectos' });
    const rows = within(table).getAllByRole('row').slice(1);
    expect(rows.map((r) => within(r).getAllByRole('rowheader')[0]?.textContent)).toEqual([
      'CS LevelRambla · cliente LEVEL',
      'OperationsEquipo de operaciones',
      'I2Iberia Express',
      'AirlinesIberia Express',
    ]);
    expect(within(table).getAllByText('No tiene')).toHaveLength(3);
  });
});

describe('REQ-UI-006 connections', () => {
  it('REQ-UI-006 shows an expired Jira token with its reason', async () => {
    renderApp(ROUTES.connections, { scenario: 'token-caducado' });
    const row = await screen.findByTestId('connection-jira-rambla');
    expect(row).toHaveTextContent('Token caducado');
    expect(row).toHaveTextContent('Caducó el');
    expect(within(row).getByRole('button', { name: 'Renovar' })).toBeInTheDocument();
  });
  it('REQ-UI-006 testing an unverified connection updates its state', async () => {
    renderApp(ROUTES.connections);
    const row = await screen.findByTestId('connection-ado-iberiaexpress');
    expect(row).toHaveTextContent('Por verificar');
    await userEvent.click(within(row).getByRole('button', { name: 'Probar' }));
    await waitFor(() => expect(row).toHaveTextContent('Conectado'));
  });
});

describe('REQ-UI-007 error state', () => {
  it('REQ-UI-007 a failing read shows an error with retry instead of a blank screen', async () => {
    renderApp(ROUTES.home, {
      override: {
        portfolio: { listProjects: () => Promise.reject(new Error('Azure DevOps no responde')) },
      },
    });
    const alert = await screen.findByTestId('error-banner', {}, { timeout: 4000 });
    expect(alert).toHaveTextContent('Azure DevOps no responde');
    expect(within(alert).getByRole('button', { name: 'Reintentar' })).toBeInTheDocument();
  });
});
