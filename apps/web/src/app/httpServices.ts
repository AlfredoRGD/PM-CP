import { createHttpConnections, createHttpSession } from '../access/infrastructure/httpAccess';
import { createHttpChangePlan } from '../change-plan/infrastructure/httpChangePlan';
import { createHttpDelivery } from '../delivery/infrastructure/httpDelivery';
import { createHttpJiraLink } from '../jira-link/infrastructure/httpJiraLink';
import { createHttpPortfolio } from '../portfolio/infrastructure/httpPortfolio';
import { createHttpSprint } from '../sprint/infrastructure/httpSprint';
import { createHttpClient } from '../shared/infrastructure/http';
import type { Services } from './services';

/** Every port backed by the local API (REQ-API-005). */
export function createHttpServices(baseUrl: string, fetchFn: typeof fetch = fetch): Services {
  const http = createHttpClient(baseUrl, fetchFn);
  return {
    session: createHttpSession(http),
    connections: createHttpConnections(http),
    portfolio: createHttpPortfolio(http),
    jiraLink: createHttpJiraLink(http),
    sprint: createHttpSprint(http),
    delivery: createHttpDelivery(http),
    changePlan: createHttpChangePlan(http),
  };
}
