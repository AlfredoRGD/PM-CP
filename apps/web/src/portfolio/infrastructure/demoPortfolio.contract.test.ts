import { violationsOf } from '../../shared/application/contract';
import { describeContract } from '../../test/describeContract';
import { PORTFOLIO_CONTRACT } from '../application/portfolio.contract';
import type { PortfolioPort } from '../application/ports';
import { createDemoPortfolio } from './demoPortfolio';

describeContract({
  portName: 'PortfolioPort',
  contract: PORTFOLIO_CONTRACT,
  adapterName: 'demo',
  make: createDemoPortfolio,
});

describe('REQ-API-001 negative control', () => {
  it('REQ-API-001 a project without a name breaks the contract', async () => {
    const demo = createDemoPortfolio();
    const broken: PortfolioPort = {
      listProjects: async () =>
        (await demo.listProjects()).map((p, i) => (i === 0 ? { ...p, name: ' ' } : p)),
    };
    expect(await violationsOf(PORTFOLIO_CONTRACT, broken)).toEqual([
      'projects have unique ids, a name and non-negative hours: cs-level has no name',
    ]);
  });
});
