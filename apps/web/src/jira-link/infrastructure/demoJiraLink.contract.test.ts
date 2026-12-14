import { violationsOf } from '../../shared/application/contract';
import { describeContract } from '../../test/describeContract';
import { JIRA_LINK_CONTRACT } from '../application/jiraLink.contract';
import type { JiraLinkPort } from '../application/ports';
import { createDemoJiraLink } from './demoJiraLink';

describeContract({
  portName: 'JiraLinkPort',
  contract: JIRA_LINK_CONTRACT,
  adapterName: 'demo',
  make: () => createDemoJiraLink(),
});
describeContract({
  portName: 'JiraLinkPort',
  contract: JIRA_LINK_CONTRACT,
  adapterName: 'demo parejas-dudosas',
  make: () => createDemoJiraLink({ doubtfulPairs: true }),
});

describe('REQ-API-001 negative control', () => {
  it('REQ-API-001 an adapter with an extra Jira operation breaks the contract', async () => {
    const withWrite = { ...createDemoJiraLink(), transitionIssue: async () => undefined };
    expect(await violationsOf<JiraLinkPort>(JIRA_LINK_CONTRACT, withWrite)).toEqual([
      'the adapter offers no operation beyond the port: unexpected operation transitionIssue',
    ]);
  });
});
