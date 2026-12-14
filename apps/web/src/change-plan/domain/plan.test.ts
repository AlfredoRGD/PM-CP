import { canRun, canStartCanary, isExpired, minutesLeft, pipelineStates, type Plan } from './plan';
import { outcomeLabel, outcomeOf, type AuditEntry } from './audit';

const now = new Date('2026-12-13T10:00:00Z');
const plan: Plan = {
  id: 'p1',
  operation: 'sprint-rollover',
  project: 'CS Level',
  createdAt: '2026-12-13T09:50:00Z',
  expiresAt: '2026-12-13T10:50:00Z',
  changes: [
    {
      itemId: 1,
      itemTitle: 't',
      itemType: 'PBI',
      field: 'Iteración',
      before: 'a',
      after: 'b',
      revision: 3,
    },
  ],
  manualJira: [],
  stage: 'computed',
  verifiedCount: 0,
};

describe('REQ-UI-040 plan review and apply', () => {
  it('REQ-UI-040 the canary is not offered until the plan has been reviewed', () => {
    expect(canStartCanary(plan, false, now)).toBe(false);
    expect(canStartCanary(plan, true, now)).toBe(true);
  });
  it('REQ-UI-040 an expired plan cannot be applied', () => {
    expect(minutesLeft(plan.expiresAt, now)).toBe(50);
    const later = new Date('2026-12-13T11:00:00Z');
    expect(isExpired(plan, later)).toBe(true);
    expect(canStartCanary(plan, true, later)).toBe(false);
  });
  it('REQ-UI-040 pipeline marks review done once ticked', () => {
    expect(pipelineStates('computed', false)).toEqual([
      'done',
      'current',
      'pending',
      'pending',
      'pending',
    ]);
    expect(pipelineStates('computed', true)).toEqual([
      'done',
      'done',
      'current',
      'pending',
      'pending',
    ]);
    expect(pipelineStates('verified', true)).toEqual(['done', 'done', 'done', 'done', 'done']);
  });
  it('REQ-UI-040 a plan with no changes cannot start', () => {
    expect(canStartCanary({ ...plan, changes: [] }, true, now)).toBe(false);
  });
});

describe('REQ-UI-042 audit outcome', () => {
  const entry: AuditEntry = {
    id: 'a',
    at: '',
    operation: 'capacity',
    project: 'x',
    changes: 5,
    applied: 4,
    rejected: 1,
  };
  it('REQ-UI-042 partial applies are shown with the rejected count', () => {
    expect(outcomeOf(entry)).toBe('partial');
    expect(outcomeLabel(entry)).toBe('4 aplicados, 1 rechazado');
  });
  it('REQ-UI-042 full applies show verified n of n', () => {
    expect(outcomeLabel({ ...entry, applied: 5, rejected: 0 })).toBe('Verificado 5 de 5');
  });
});

describe('REQ-API-001 the write rail moves one stage at a time', () => {
  it('REQ-API-001 the canary runs only on a computed plan', () => {
    expect(canRun('canary', { stage: 'computed' })).toBe(true);
    expect(canRun('canary', { stage: 'discarded' })).toBe(false);
  });

  it('REQ-API-001 the rest runs only after a verified canary', () => {
    expect(canRun('rest', { stage: 'canary-verified' })).toBe(true);
    expect(canRun('rest', { stage: 'computed' })).toBe(false);
    expect(canRun('rest', { stage: 'discarded' })).toBe(false);
  });
});
