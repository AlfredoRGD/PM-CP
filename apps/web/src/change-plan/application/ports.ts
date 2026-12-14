import type { AuditEntry } from '../domain/audit';
import type { OperationId, Plan } from '../domain/plan';

/** What an operation screen sends to get a plan; the backend selects items and builds changes. */
export interface PlanRequest {
  readonly operation: OperationId;
  readonly project: string;
  readonly params: Readonly<Record<string, unknown>>;
}

export interface ChangePlanPort {
  request(request: PlanRequest): Promise<Plan>;
  get(planId: string): Promise<Plan>;
  latest(): Promise<Plan | null>;
  runCanary(planId: string): Promise<Plan>;
  applyRest(planId: string): Promise<Plan>;
  discard(planId: string): Promise<Plan>;
  audit(): Promise<readonly AuditEntry[]>;
}
