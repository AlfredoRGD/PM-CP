import { FluentProvider, teamsLightTheme } from '@fluentui/react-components';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { useState, type ReactNode } from 'react';
import { RouterProvider, type createBrowserRouter } from 'react-router';
import { ConnectionsPortProvider, SessionPortProvider } from '../access/ui/ports';
import { ChangePlanPortProvider } from '../change-plan/ui/ports';
import { DeliveryPortProvider } from '../delivery/ui/ports';
import { JiraLinkPortProvider } from '../jira-link/ui/ports';
import { PortfolioPortProvider } from '../portfolio/ui/ports';
import { SprintPortProvider } from '../sprint/ui/ports';
import { AppModeProvider, type AppMode } from '../shared/ui/AppMode';
import type { Services } from './services';

export function Providers({
  services,
  mode,
  children,
}: {
  services: Services;
  mode: AppMode;
  children: ReactNode;
}) {
  const [client] = useState(
    () =>
      new QueryClient({ defaultOptions: { queries: { retry: 1, refetchOnWindowFocus: false } } }),
  );
  return (
    <FluentProvider theme={teamsLightTheme} style={{ height: '100%', background: 'transparent' }}>
      <QueryClientProvider client={client}>
        <AppModeProvider mode={mode}>
          <SessionPortProvider value={services.session}>
            <ConnectionsPortProvider value={services.connections}>
              <PortfolioPortProvider value={services.portfolio}>
                <JiraLinkPortProvider value={services.jiraLink}>
                  <SprintPortProvider value={services.sprint}>
                    <DeliveryPortProvider value={services.delivery}>
                      <ChangePlanPortProvider value={services.changePlan}>
                        {children}
                      </ChangePlanPortProvider>
                    </DeliveryPortProvider>
                  </SprintPortProvider>
                </JiraLinkPortProvider>
              </PortfolioPortProvider>
            </ConnectionsPortProvider>
          </SessionPortProvider>
        </AppModeProvider>
      </QueryClientProvider>
    </FluentProvider>
  );
}

export function App({
  services,
  mode,
  router,
}: {
  services: Services;
  mode: AppMode;
  router: ReturnType<typeof createBrowserRouter>;
}) {
  return (
    <Providers services={services} mode={mode}>
      <RouterProvider router={router} />
    </Providers>
  );
}
