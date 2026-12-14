import { confirmedPairs, type PairProposal } from './pairs';

const proposal = (key: string): PairProposal => ({
  jira: { key, type: 'Historia', state: 'To Do', priority: 'High', title: key },
  ado: { id: 1, type: 'PBI', state: 'New', priority: 2, title: key },
  confidence: 'high',
  rationale: '',
  otherCandidates: 0,
});

describe('REQ-UI-010 matching requires explicit confirmation', () => {
  it('REQ-UI-010 nothing is linked without a confirmation', () => {
    const list = [proposal('J-1'), proposal('J-2'), proposal('J-3')];
    expect(confirmedPairs(list, new Map())).toEqual([]);
    const decisions = new Map([
      ['J-1', 'confirmed'],
      ['J-2', 'rejected'],
    ] as const);
    expect(confirmedPairs(list, decisions).map((p) => p.jira.key)).toEqual(['J-1']);
  });
});
