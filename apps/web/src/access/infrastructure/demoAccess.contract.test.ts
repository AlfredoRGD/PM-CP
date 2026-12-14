import { violationsOf } from '../../shared/application/contract';
import { describeContract } from '../../test/describeContract';
import { CONNECTIONS_CONTRACT, SESSION_CONTRACT } from '../application/access.contract';
import type { ConnectionsPort } from '../application/ports';
import { createDemoConnections, createDemoSession } from './demoAccess';

describeContract({
  portName: 'SessionPort',
  contract: SESSION_CONTRACT,
  adapterName: 'demo',
  make: () => createDemoSession(false),
});
describeContract({
  portName: 'ConnectionsPort',
  contract: CONNECTIONS_CONTRACT,
  adapterName: 'demo',
  make: () => createDemoConnections({ jiraExpired: false }),
});

describe('REQ-API-001 negative control', () => {
  it('REQ-API-001 an adapter that echoes the token breaks the contract', async () => {
    const demo = createDemoConnections({ jiraExpired: false });
    const leaky: ConnectionsPort = {
      ...demo,
      saveJiraToken: async (token) => ({ savedAt: new Date().toISOString(), token }) as never,
    };
    expect(await violationsOf(CONNECTIONS_CONTRACT, leaky)).toEqual([
      'saving secrets returns only when they were saved: receipt is not just savedAt',
      'saving secrets returns only when they were saved: a saved secret is returned back',
    ]);
  });
});
