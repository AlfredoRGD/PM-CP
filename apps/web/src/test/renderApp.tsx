import { render } from '@testing-library/react';
import { createMemoryRouter, RouterProvider } from 'react-router';
import { Providers } from '../app/App';
import { createDemoServices, scenarioFromUrl } from '../app/demoServices';
import { routes } from '../app/routes';
import type { Services } from '../app/services';

interface Options {
  signedIn?: boolean;
  /** Same values as ?escenario= in the browser. */
  scenario?: string;
  override?: Partial<Services>;
}

/** Renders the whole app at a path with demo adapters (optionally overriding some ports). */
export function renderApp(
  path: string,
  { signedIn = true, scenario, override = {} }: Options = {},
) {
  const demo = {
    ...scenarioFromUrl(scenario === undefined ? '' : `?escenario=${scenario}`),
    signedIn,
  };
  const services = { ...createDemoServices(demo), ...override };
  const router = createMemoryRouter(routes, { initialEntries: [path] });
  const view = render(
    <Providers
      services={services}
      mode={{ demo: true, scenario: demo.scenario, unknownScenario: demo.unknownScenario }}
    >
      <RouterProvider router={router} />
    </Providers>,
  );
  return { ...view, router, services };
}
