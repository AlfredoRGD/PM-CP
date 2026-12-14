/** Every write goes plan → review → canary → rest → verified (docs/constitution.md). */
export type OperationId =
  | 'link-confirm'
  | 'state-coherence'
  | 'sprint-rollover'
  | 'sprint-clone'
  | 'capacity'
  | 'sprint-compose'
  | 'child-from-context'
  | 'delivery-deployed'
  | 'delivery-relation'
  | 'undo';

export const OPERATION_LABEL: Record<OperationId, string> = {
  'link-confirm': 'Igualación de ítems',
  'state-coherence': 'Coherencia de estados',
  'sprint-rollover': 'Generar sprint',
  'sprint-clone': 'Clonar sprint',
  capacity: 'Capacidad',
  'sprint-compose': 'Conformar sprint',
  'child-from-context': 'Nuevos ítems y tareas',
  'delivery-deployed': 'Delivery a Deployed',
  'delivery-relation': 'Relación con la delivery',
  undo: 'Deshacer',
};

export interface PlanChange {
  readonly itemId: number;
  readonly itemTitle: string;
  readonly itemType: string;
  readonly field: string;
  readonly before: string;
  readonly after: string;
  /** Revision read when the plan was computed; Azure DevOps rejects the change if it moved. */
  readonly revision: number;
}

export type PlanStage = 'computed' | 'reviewed' | 'canary-verified' | 'verified' | 'discarded';

export interface Plan {
  readonly id: string;
  readonly operation: OperationId;
  readonly project: string;
  readonly createdAt: string;
  readonly expiresAt: string;
  readonly changes: readonly PlanChange[];
  /** Changes the console cannot make (Jira is read-only): listed for manual action. */
  readonly manualJira: readonly string[];
  readonly stage: PlanStage;
  readonly verifiedCount: number;
}

export const PIPELINE = [
  'Plan calculado',
  'Revisión',
  'Prueba con un ítem',
  'Resto de cambios',
  'Verificado',
] as const;

const STAGE_INDEX: Record<PlanStage, number> = {
  computed: 1,
  reviewed: 2,
  'canary-verified': 3,
  verified: 5,
  discarded: 0,
};

export type StepState = 'done' | 'current' | 'pending';

/** State of each pipeline step for a plan, given whether the user ticked "reviewed". */
export function pipelineStates(stage: PlanStage, reviewed: boolean): StepState[] {
  const doneUpTo = stage === 'computed' && reviewed ? 2 : STAGE_INDEX[stage];
  return PIPELINE.map((_, index) => {
    if (index < doneUpTo) return 'done';
    return index === doneUpTo ? 'current' : 'pending';
  });
}

export const PLAN_TTL_MINUTES = 60;

/** The rail moves one stage at a time: the canary needs a computed plan, the rest a verified canary. */
const REQUIRED_STAGE = { canary: 'computed', rest: 'canary-verified' } as const satisfies Record<
  string,
  PlanStage
>;

export type RailStep = keyof typeof REQUIRED_STAGE;

export function canRun(step: RailStep, plan: Pick<Plan, 'stage'>): boolean {
  return plan.stage === REQUIRED_STAGE[step];
}

export function minutesLeft(expiresAt: string, now: Date): number {
  return Math.max(0, Math.ceil((Date.parse(expiresAt) - now.getTime()) / 60_000));
}

export function isExpired(plan: Pick<Plan, 'expiresAt'>, now: Date): boolean {
  return minutesLeft(plan.expiresAt, now) === 0;
}

/** Canary may start only on a fresh plan that the user has reviewed. */
export function canStartCanary(plan: Plan, reviewed: boolean, now: Date): boolean {
  return plan.stage === 'computed' && reviewed && !isExpired(plan, now) && plan.changes.length > 0;
}
