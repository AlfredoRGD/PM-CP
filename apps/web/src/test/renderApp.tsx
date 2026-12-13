import { render } from '@testing-library/react';
import { createMemoryRouter, RouterProvider } from 'react-router';
import { Providers } from '../app/App';
import { createDemoServices } from '../app/demoServices';
import { routes } from '../app/routes';
import type { Services } from '../app/services';

interface Options {
  signedIn?: boolean;
  jiraExpired?: boolean;
  override?: Partial<Services>;
}

/** Renders the whole app at a path with demo adapters (optionally overriding some ports). */
export function renderApp(
  path: string,
  { signedIn = true, jiraExpired = false, override = {} }: Options = {},
) {
  const services = { ...createDemoServices({ signedIn, jiraExpired }), ...override };
  const router = createMemoryRouter(routes, { initialEntries: [path] });
  const view = render(
    <Providers services={services} mode={{ demo: true }}>
      <RouterProvider router={router} />
    </Providers>,
  );
  return { ...view, router, services };
}
