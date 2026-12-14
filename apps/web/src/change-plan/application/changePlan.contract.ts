import { rejects, unless, type Contract } from '../../shared/application/contract';
import { PLAN_TTL_MINUTES } from '../domain/plan';
import type { ChangePlanPort, PlanRequest } from './ports';

const ROLLOVER: PlanRequest = { operation: 'sprint-rollover', project: 'cs-level', params: {} };
const MINUTE_MS = 60_000;

/** REQ-API-001: the write rail any ChangePlanPort adapter must enforce (Constitution Art. VI). */
export const CHANGE_PLAN_CONTRACT: Contract<ChangePlanPort> = {
  'a new plan is computed, expires in 60 minutes and records each item revision': async (port) => {
    const plan = await port.request(ROLLOVER);
    const ttl = Date.parse(plan.expiresAt) - Date.parse(plan.createdAt);
    return [
      ...unless(plan.stage === 'computed', `stage is ${plan.stage}`),
      ...unless(ttl === PLAN_TTL_MINUTES * MINUTE_MS, `expires after ${ttl} ms`),
      ...unless(plan.changes.length > 0, 'plan has no changes'),
      ...unless(
        plan.changes.every((c) => Number.isInteger(c.revision) && c.revision >= 0),
        'a change has no revision',
      ),
    ];
  },
  'the rest is refused until the canary is verified': async (port) => {
    const plan = await port.request(ROLLOVER);
    return unless(await rejects(() => port.applyRest(plan.id)), 'applyRest ran without canary');
  },
  'canary then rest verifies every change and adds one audit entry': async (port) => {
    const plan = await port.request(ROLLOVER);
    const before = (await port.audit()).length;
    const canary = await port.runCanary(plan.id);
    const done = await port.applyRest(plan.id);
    return [
      ...unless(canary.stage === 'canary-verified' && canary.verifiedCount === 1, 'bad canary'),
      ...unless(done.stage === 'verified', `final stage is ${done.stage}`),
      ...unless(done.verifiedCount === plan.changes.length, 'not every change was verified'),
      ...unless((await port.audit()).length === before + 1, 'audit did not grow by one'),
    ];
  },
  'a discarded plan cannot be applied': async (port) => {
    const plan = await port.request(ROLLOVER);
    await port.discard(plan.id);
    return [
      ...unless(await rejects(() => port.runCanary(plan.id)), 'canary ran on a discarded plan'),
      ...unless(await rejects(() => port.applyRest(plan.id)), 'rest ran on a discarded plan'),
    ];
  },
};
