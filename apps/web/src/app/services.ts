import type { ConnectionsPort, SessionPort } from '../access/application/ports';
import type { ChangePlanPort } from '../change-plan/application/ports';
import type { DeliveryPort } from '../delivery/application/ports';
import type { JiraLinkPort } from '../jira-link/application/ports';
import type { PortfolioPort } from '../portfolio/application/ports';
import type { SprintPort } from '../sprint/application/ports';

/** Every port the UI needs. The composition root decides which adapter backs each one. */
export interface Services {
  readonly session: SessionPort;
  readonly connections: ConnectionsPort;
  readonly portfolio: PortfolioPort;
  readonly jiraLink: JiraLinkPort;
  readonly sprint: SprintPort;
  readonly delivery: DeliveryPort;
  readonly changePlan: ChangePlanPort;
}
