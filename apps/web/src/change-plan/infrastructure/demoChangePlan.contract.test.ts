import { violationsOf } from '../../shared/application/contract';
import { describeContract } from '../../test/describeContract';
import { CHANGE_PLAN_CONTRACT } from '../application/changePlan.contract';
import type { ChangePlanPort } from '../application/ports';
import { createDemoChangePlan } from './demoChangePlan';

describeContract({
  portName: 'ChangePlanPort',
  contract: CHANGE_PLAN_CONTRACT,
  adapterName: 'demo',
  make: () => createDemoChangePlan(),
});

describe('REQ-API-001 negative control', () => {
  it('REQ-API-001 a rail that applies the rest without a canary breaks the contract', async () => {
    const demo = createDemoChangePlan();
    const skipsCanary: ChangePlanPort = {
      ...demo,
      applyRest: async (id) => {
        await demo.runCanary(id).catch(() => undefined);
        return demo.applyRest(id);
      },
    };
    const violations = await violationsOf(CHANGE_PLAN_CONTRACT, skipsCanary);
    expect(violations).toEqual([
      'the rest is refused until the canary is verified: applyRest ran without canary',
    ]);
  });
});
