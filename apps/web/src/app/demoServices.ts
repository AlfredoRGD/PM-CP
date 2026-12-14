import { createDemoConnections, createDemoSession } from '../access/infrastructure/demoAccess';
import { createDemoChangePlan } from '../change-plan/infrastructure/demoChangePlan';
import { createDemoDelivery } from '../delivery/infrastructure/demoDelivery';
import { createDemoJiraLink } from '../jira-link/infrastructure/demoJiraLink';
import { createDemoPortfolio } from '../portfolio/infrastructure/demoPortfolio';
import { createDemoSprint } from '../sprint/infrastructure/demoSprint';
import type { Services } from './services';

/** Named example scenarios selectable with ?escenario=<name> (REQ-UI-008). */
export const SCENARIOS = [
  'token-caducado',
  'sprint-a-medias',
  'parejas-dudosas',
  'delivery-incompleta',
  'capacidad-excedida',
  'sesion-caduca',
] as const;

/** In scenario sesion-caduca the session expires this long after the page opens. */
const DEMO_SESSION_EXPIRY_MS = 20_000;
export type ScenarioName = (typeof SCENARIOS)[number];

export interface DemoScenario {
  /** Start with a session already open (skips the login screen). */
  readonly signedIn: boolean;
  /** Selected scenario; null means the default example data. */
  readonly scenario: ScenarioName | null;
  /** Name asked for in the URL that does not exist; the default data is loaded instead. */
  readonly unknownScenario?: string;
}

const isScenario = (name: string): name is ScenarioName =>
  (SCENARIOS as readonly string[]).includes(name);

/** Demo scenario from the URL: ?sesion=1&escenario=capacidad-excedida */
export function scenarioFromUrl(search: string): DemoScenario {
  const params = new URLSearchParams(search);
  const signedIn = params.get('sesion') === '1';
  const name = params.get('escenario');
  if (name === null || name === '') return { signedIn, scenario: null };
  return isScenario(name)
    ? { signedIn, scenario: name }
    : { signedIn, scenario: null, unknownScenario: name };
}

export function createDemoServices({ signedIn, scenario }: DemoScenario): Services {
  return {
    session: createDemoSession(
      signedIn,
      scenario === 'sesion-caduca' ? { expireAfterMs: DEMO_SESSION_EXPIRY_MS } : {},
    ),
    connections: createDemoConnections({ jiraExpired: scenario === 'token-caducado' }),
    portfolio: createDemoPortfolio(),
    jiraLink: createDemoJiraLink({ doubtfulPairs: scenario === 'parejas-dudosas' }),
    sprint: createDemoSprint({
      overloaded: scenario === 'capacidad-excedida',
      midSprint: scenario === 'sprint-a-medias',
    }),
    delivery: createDemoDelivery({ incomplete: scenario === 'delivery-incompleta' }),
    changePlan: createDemoChangePlan(),
  };
}
