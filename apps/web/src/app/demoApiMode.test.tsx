import { render, screen } from '@testing-library/react';
import { createMemoryRouter, RouterProvider } from 'react-router';
import { ROUTES } from '../shared/ui/routes';
import { Providers } from './App';
import { chooseServices } from './composition';
import { routes } from './routes';

const API = '/api';
const SESSION = {
  displayName: 'Usuario',
  initials: 'U',
  organization: 'X',
  secondFactorDone: true,
};

describe('REQ-API-014 demo-API mode shows the demonstration notice', () => {
  it('REQ-API-014 an API fed by the simulator marks the mode and shows the notice', async () => {
    const fetchFn: typeof fetch = async () =>
      new Response(JSON.stringify(SESSION), { status: 200 });
    const { services, mode } = chooseServices(API, '', { fetchFn, simulator: true });
    expect(mode).toEqual({ demo: false, simulator: true });
    const router = createMemoryRouter(routes, { initialEntries: [ROUTES.home] });
    render(
      <Providers services={services} mode={mode}>
        <RouterProvider router={router} />
      </Providers>,
    );
    expect(await screen.findByTestId('demo-banner')).toHaveTextContent('simulador');
  });
});
