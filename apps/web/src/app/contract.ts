import type { ConnectionsPort, SessionPort } from '../access/application/ports';
import type { ChangePlanPort } from '../change-plan/application/ports';
import type { DeliveryPort } from '../delivery/application/ports';
import type { JiraLinkPort } from '../jira-link/application/ports';
import type { PortfolioPort } from '../portfolio/application/ports';
import type { SprintPort } from '../sprint/application/ports';

/** 'api' = has an operation in docs/api/openapi.json; 'client' = lives in the browser only. */
type Exposure = 'api' | 'client';
type PortMap<Port> = Record<keyof Port, Exposure>;

// Typed per port: adding a port method without listing it here fails to compile (REQ-API-002).
const ACCESS: PortMap<SessionPort> & PortMap<ConnectionsPort> = {
  current: 'api',
  signIn: 'api',
  signOut: 'api',
  // Expiry is noticed by the client (a refused request), not called on the API.
  onExpired: 'client',
  list: 'api',
  check: 'api',
  saveJiraToken: 'api',
  saveEntraIds: 'api',
};
const PORTFOLIO: PortMap<PortfolioPort> = { listProjects: 'api' };
const JIRA_LINK: PortMap<JiraLinkPort> = {
  matching: 'api',
  linkedPairs: 'api',
  dictionary: 'api',
  saveDictionary: 'api',
  fieldMap: 'api',
};
const SPRINT: PortMap<SprintPort> = {
  sprints: 'api',
  rolloverPreview: 'api',
  capacity: 'api',
  composeInput: 'api',
  parents: 'api',
  proposeTasks: 'api',
};
const DELIVERY: PortMap<DeliveryPort> = { deliveries: 'api', items: 'api' };
const CHANGE_PLAN: PortMap<ChangePlanPort> = {
  request: 'api',
  get: 'api',
  latest: 'api',
  runCanary: 'api',
  applyRest: 'api',
  discard: 'api',
  audit: 'api',
};

const PORTS: Record<string, Record<string, Exposure>> = {
  access: ACCESS,
  portfolio: PORTFOLIO,
  'jira-link': JIRA_LINK,
  sprint: SPRINT,
  delivery: DELIVERY,
  'change-plan': CHANGE_PLAN,
};

/** Operation ids `<context>.<method>` every API must offer. */
export const API_OPERATIONS: readonly string[] = Object.entries(PORTS).flatMap(([context, port]) =>
  Object.entries(port)
    .filter(([, exposure]) => exposure === 'api')
    .map(([method]) => `${context}.${method}`),
);

type Operation = { readonly operationId?: string };
export interface ApiDocument {
  readonly paths: Readonly<Record<string, Readonly<Record<string, Operation>>>>;
}

const operationsOf = (doc: ApiDocument) =>
  Object.entries(doc.paths).flatMap(([path, methods]) =>
    Object.entries(methods).map(([method, op]) => ({ path, method, id: op.operationId ?? '' })),
  );

/** REQ-API-002: the document and the ports describe the same operations, each exactly once. */
export function driftProblems(doc: ApiDocument): string[] {
  const documented = operationsOf(doc).map((o) => o.id);
  const repeated = documented.filter((id, i) => documented.indexOf(id) !== i);
  return [
    ...API_OPERATIONS.filter((id) => !documented.includes(id)).map(
      (id) => `${id} is not documented`,
    ),
    ...documented
      .filter((id) => !API_OPERATIONS.includes(id))
      .map((id) => `${id} has no port method`),
    ...repeated.map((id) => `${id} is documented twice`),
  ];
}

const READ = 'get';
// Writes only on the plan rail, the session and the console's own connections and dictionaries;
// /jira is never writable (Art. VI, VII; /dictionaries approved by Alfred, SPEC-API-1 §9).
const WRITABLE = /^\/(plans|session|connections|dictionaries)(\/|$)/;

/** REQ-API-003: Jira is read-only and Azure DevOps changes only through plans. */
export function safetyProblems(doc: ApiDocument): string[] {
  return operationsOf(doc)
    .filter(({ path, method }) => method !== READ && !WRITABLE.test(path))
    .map(({ path, method }) => `${method.toUpperCase()} ${path} writes outside the allowed paths`);
}
