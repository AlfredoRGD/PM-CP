import { violationsOf } from '../../shared/application/contract';
import { describeContract } from '../../test/describeContract';
import type { SprintPort } from '../application/ports';
import { SPRINT_CONTRACT } from '../application/sprint.contract';
import { createDemoSprint } from './demoSprint';

describeContract({
  portName: 'SprintPort',
  contract: SPRINT_CONTRACT,
  adapterName: 'demo',
  make: () => createDemoSprint(),
});
describeContract({
  portName: 'SprintPort',
  contract: SPRINT_CONTRACT,
  adapterName: 'demo capacidad-excedida + sprint-a-medias',
  make: () => createDemoSprint({ overloaded: true, midSprint: true }),
});

describe('REQ-API-001 negative control', () => {
  it('REQ-API-001 an open state the project does not have breaks the contract', async () => {
    const demo = createDemoSprint();
    const guessed: SprintPort = {
      ...demo,
      sprints: async (project) => {
        const s = await demo.sprints(project);
        return { ...s, openStates: [...s.openStates, 'In Progress (supuesto)'] };
      },
    };
    expect(await violationsOf(SPRINT_CONTRACT, guessed)).toEqual([
      'sprints and open states come from the project: In Progress (supuesto) is not a state',
    ]);
  });
});
