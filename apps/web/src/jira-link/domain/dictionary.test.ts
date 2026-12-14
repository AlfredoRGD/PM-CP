import { classify, compareStates, meaningOf, type StateDictionary } from './dictionary';

const dictionary: StateDictionary = {
  pairKind: 'pbi-story',
  meanings: [
    {
      id: 'pending',
      label: 'Pendiente',
      ado: ['New', 'Approved'],
      jira: ['To Do'],
      description: '',
      doneFor: 'none',
    },
    {
      id: 'doing',
      label: 'En curso',
      ado: ['Committed'],
      jira: ['In Progress'],
      description: '',
      doneFor: 'none',
    },
    {
      id: 'review',
      label: 'En validación',
      ado: ['Done'],
      jira: ['In Review'],
      description: '',
      doneFor: 'team',
    },
    {
      id: 'delivered',
      label: 'Entregado',
      ado: ['Deployed'],
      jira: ['Done'],
      description: '',
      doneFor: 'both',
    },
  ],
  unclassified: [{ side: 'jira', state: 'Blocked', usedByLinkedItems: 1 }],
};

describe('REQ-JIR-001 state comparison through the dictionary', () => {
  it('REQ-JIR-001 Done in Azure DevOps equals In Review in Jira, not Done', () => {
    expect(compareStates(dictionary, 'Done', 'In Review').kind).toBe('coherent');
    expect(compareStates(dictionary, 'Done', 'Done').kind).toBe('jira-ahead');
  });
  it('REQ-JIR-001 two Azure DevOps states can map to one Jira state', () => {
    expect(compareStates(dictionary, 'Approved', 'To Do').kind).toBe('coherent');
    expect(meaningOf(dictionary, 'ado', 'New')?.id).toBe('pending');
  });
  it('REQ-JIR-001 reports which side is ahead and the target state', () => {
    expect(compareStates(dictionary, 'Done', 'In Progress')).toMatchObject({
      kind: 'ado-ahead',
      jiraTarget: 'In Review',
    });
    expect(compareStates(dictionary, 'Committed', 'Done')).toMatchObject({
      kind: 'jira-ahead',
      adoTarget: 'Deployed',
    });
  });
});

describe('REQ-JIR-002 unclassified states block comparison', () => {
  it('REQ-JIR-002 an unknown state is never guessed', () => {
    expect(compareStates(dictionary, 'Done', 'Blocked')).toEqual({
      kind: 'unclassified',
      side: 'jira',
      state: 'Blocked',
    });
    expect(compareStates(dictionary, 'Weird', 'Done')).toEqual({
      kind: 'unclassified',
      side: 'ado',
      state: 'Weird',
    });
  });
  it('REQ-JIR-002 classifying a state removes it from the unclassified list', () => {
    const next = classify(dictionary, dictionary.unclassified[0]!, 'doing');
    expect(next.unclassified).toHaveLength(0);
    expect(compareStates(next, 'Committed', 'Blocked').kind).toBe('coherent');
    expect(dictionary.unclassified).toHaveLength(1);
  });
});
