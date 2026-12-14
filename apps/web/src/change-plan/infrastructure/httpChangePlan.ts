import { segment, type HttpClient } from '../../shared/infrastructure/http';
import type { ChangePlanPort } from '../application/ports';
import type { Plan } from '../domain/plan';

/** The only write path to Azure DevOps: the API applies a plan stage by stage (Art. VI). */
export function createHttpChangePlan(http: HttpClient): ChangePlanPort {
  const step = (id: string, action: string) =>
    http.send<Plan>('POST', `/plans/${segment(id)}/${action}`);
  return {
    request: (request) => http.send('POST', '/plans', request),
    get: (id) => http.get(`/plans/${segment(id)}`),
    latest: () => http.get('/plans/latest'),
    runCanary: (id) => step(id, 'canary'),
    applyRest: (id) => step(id, 'rest'),
    discard: (id) => step(id, 'discard'),
    audit: () => http.get('/plans/audit'),
  };
}
