import { createDemoConnections, createDemoSession } from '../access/infrastructure/demoAccess';
import { createDemoChangePlan } from '../change-plan/infrastructure/demoChangePlan';
import { createDemoDelivery } from '../delivery/infrastructure/demoDelivery';
import { createDemoJiraLink } from '../jira-link/infrastructure/demoJiraLink';
import { createDemoPortfolio } from '../portfolio/infrastructure/demoPortfolio';
import { createDemoSprint } from '../sprint/infrastructure/demoSprint';
import type { Services } from './services';

export interface DemoScenario {
  /** Start with a session already open (skips the login screen). */
  readonly signedIn: boolean;
  /** Jira token shown as expired in Conexiones. */
  readonly jiraExpired: boolean;
}

/** Demo scenario from the URL: ?sesion=1&escenario=token-caducado */
export function scenarioFromUrl(search: string): DemoScenario {
  const params = new URLSearchParams(search);
  return {
    signedIn: params.get('sesion') === '1',
    jiraExpired: params.get('escenario') === 'token-caducado',
  };
}

export function createDemoServices(scenario: DemoScenario): Services {
  return {
    session: createDemoSession(scenario.signedIn),
    connections: createDemoConnections({ jiraExpired: scenario.jiraExpired }),
    portfolio: createDemoPortfolio(),
    jiraLink: createDemoJiraLink(),
    sprint: createDemoSprint(),
    delivery: createDemoDelivery(),
    changePlan: createDemoChangePlan(),
  };
}
