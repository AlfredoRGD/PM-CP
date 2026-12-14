import { clone, delay } from '../../shared/infrastructure/delay';
import type { ChangePlanPort, PlanRequest } from '../application/ports';
import type { AuditEntry } from '../domain/audit';
import {
  canRun,
  PLAN_TTL_MINUTES,
  type OperationId,
  type Plan,
  type PlanChange,
  type RailStep,
} from '../domain/plan';

const CANARY_REFUSED = 'La prueba con un ítem solo se hace sobre un plan recién calculado.';
const REST_REFUSED = 'El resto de cambios solo se aplica tras verificar la prueba con un ítem.';

const CURRENT = 'Sprint 25 (ejemplo)';
const NEXT = 'Sprint 26 (ejemplo)';

const SAMPLE_ITEMS = [
  {
    itemId: 5132,
    itemTitle: 'Vista de detalle de PNR para el agente',
    itemType: 'PBI',
    revision: 14,
  },
  {
    itemId: 5151,
    itemTitle: 'Panel: se pierde el filtro al recargar',
    itemType: 'Bug',
    revision: 6,
  },
  {
    itemId: 5166,
    itemTitle: 'Subir la versión del SDK de telefonía',
    itemType: 'PBI',
    revision: 9,
  },
  {
    itemId: 5170,
    itemTitle: 'Error al cerrar sesión con llamada activa',
    itemType: 'Bug',
    revision: 3,
  },
  {
    itemId: 5140,
    itemTitle: 'KPI de llamadas atendidas por franja',
    itemType: 'PBI',
    revision: 11,
  },
] as const;

type Draft = { changes: PlanChange[]; manualJira: string[] };

type FieldChange = Pick<PlanChange, 'field' | 'before' | 'after'>;

function sample(count: number, { field, before, after }: FieldChange): PlanChange[] {
  return Array.from({ length: count }, (_, i) => {
    const base = SAMPLE_ITEMS[i % SAMPLE_ITEMS.length] ?? SAMPLE_ITEMS[0];
    return {
      ...base,
      itemId: base.itemId + Math.floor(i / SAMPLE_ITEMS.length) * 100,
      field,
      before,
      after,
    };
  });
}

const DRAFTS: Record<OperationId, (params: Readonly<Record<string, unknown>>) => Draft> = {
  'sprint-rollover': () => ({
    changes: sample(19, { field: 'Iteración', before: CURRENT, after: NEXT }),
    manualJira: [],
  }),
  'sprint-clone': () => ({
    changes: sample(12, { field: 'Alta en iteración', before: '—', after: NEXT }),
    manualJira: [],
  }),
  'link-confirm': (p) => ({
    changes: sample(Number(p['pairs'] ?? 1), {
      field: 'Hipervínculo a Jira',
      before: '—',
      after: 'J-214 (ejemplo)',
    }),
    manualJira: [],
  }),
  'state-coherence': () => ({
    changes: [
      {
        ...SAMPLE_ITEMS[0],
        itemId: 5101,
        itemTitle: 'Histórico de llamadas del agente',
        field: 'Estado',
        before: 'Committed',
        after: 'Deployed',
      },
    ],
    manualJira: ['J-221: pasar de In Progress a In Review', 'J-205: pasar de In Review a Done'],
  }),
  capacity: () => ({
    changes: sample(2, { field: 'Días libres', before: '0', after: '2' }),
    manualJira: [],
  }),
  'sprint-compose': (p) => ({
    changes: sample(Number(p['items'] ?? 5), {
      field: 'Iteración',
      before: 'Backlog',
      after: NEXT,
    }),
    manualJira: [],
  }),
  'child-from-context': (p) => ({
    changes: sample(Number(p['tasks'] ?? 4), {
      field: 'Nueva tarea hija',
      before: '—',
      after: 'Task',
    }),
    manualJira: [],
  }),
  'delivery-deployed': () => ({
    changes: sample(3, { field: 'Estado', before: 'Done', after: 'Deployed' }),
    manualJira: ['J-214, J-221, J-230: cerrar en Jira'],
  }),
  'delivery-relation': () => ({
    changes: sample(1, {
      field: 'Relación con la delivery',
      before: '—',
      after: 'Hija de la delivery',
    }),
    manualJira: [],
  }),
  undo: () => ({
    changes: sample(2, { field: 'Días libres', before: '2', after: '0' }),
    manualJira: [],
  }),
};

const AUDIT_SEED: AuditEntry[] = [
  {
    id: 'a3',
    at: '2026-12-13T10:12:00',
    operation: 'capacity',
    project: 'Operations',
    changes: 2,
    applied: 2,
    rejected: 0,
  },
  {
    id: 'a2',
    at: '2026-12-12T17:40:00',
    operation: 'sprint-rollover',
    project: 'I2',
    changes: 18,
    applied: 18,
    rejected: 0,
  },
  {
    id: 'a1',
    at: '2026-12-12T09:05:00',
    operation: 'state-coherence',
    project: 'CS Level',
    changes: 5,
    applied: 4,
    rejected: 1,
    rejectionReason: 'El ítem había cambiado desde el plan',
  },
];

/** In-memory write rail: no network, no writes; mirrors the stages the real rail will go through. */
export function createDemoChangePlan(now: () => Date = () => new Date()): ChangePlanPort {
  const plans = new Map<string, Plan>();
  const audit = [...AUDIT_SEED];
  let sequence = 0;

  const find = (id: string): Plan => {
    const plan = plans.get(id);
    if (plan === undefined) throw new Error('El plan no existe o ya se descartó.');
    return plan;
  };
  const ready = (id: string, step: RailStep, refusal: string): Plan => {
    const plan = find(id);
    if (!canRun(step, plan)) throw new Error(refusal);
    return plan;
  };
  const save = (plan: Plan) => {
    plans.set(plan.id, plan);
    return delay(clone(plan), 400);
  };

  return {
    request: ({ operation, project, params }: PlanRequest) => {
      sequence += 1;
      const created = now();
      const draft = DRAFTS[operation](params);
      return save({
        id: `${created.toISOString().slice(0, 16).replace(':', '-')}-${operation}-${sequence}`,
        operation,
        project,
        createdAt: created.toISOString(),
        expiresAt: new Date(created.getTime() + PLAN_TTL_MINUTES * 60_000).toISOString(),
        ...draft,
        stage: 'computed',
        verifiedCount: 0,
      });
    },
    get: (id) => delay(clone(find(id))),
    latest: () => delay(clone([...plans.values()].at(-1) ?? null)),
    // async so a refusal reaches the caller as a rejected promise, like a failed request.
    runCanary: async (id) => {
      const plan = ready(id, 'canary', CANARY_REFUSED);
      return save({ ...plan, stage: 'canary-verified', verifiedCount: 1 });
    },
    applyRest: async (id) => {
      const plan = ready(id, 'rest', REST_REFUSED);
      audit.unshift({
        id: `a${audit.length + 1}`,
        at: now().toISOString().slice(0, 19),
        operation: plan.operation,
        project: plan.project,
        changes: plan.changes.length,
        applied: plan.changes.length,
        rejected: 0,
      });
      return save({ ...plan, stage: 'verified', verifiedCount: plan.changes.length });
    },
    discard: (id) => save({ ...find(id), stage: 'discarded' }),
    audit: () => delay(clone(audit)),
  };
}
