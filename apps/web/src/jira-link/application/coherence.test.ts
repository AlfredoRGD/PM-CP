import type { StateDictionary } from '../domain/dictionary';
import { coherenceReport, explain, jiraInstruction } from './coherence';

const dictionary: StateDictionary = {
  pairKind: 'pbi-story',
  meanings: [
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
  ],
  unclassified: [],
};
const pair = (adoState: string, jiraState: string) => ({
  title: 't',
  jiraKey: 'J-1',
  adoId: 1,
  adoState,
  jiraState,
});

describe('REQ-UI-011 coherence report', () => {
  it('REQ-UI-011 splits differences, unclassified and coherent pairs', () => {
    const report = coherenceReport(
      [pair('Done', 'In Progress'), pair('Done', 'Blocked'), pair('Committed', 'In Progress')],
      dictionary,
    );
    expect(report.differences).toHaveLength(1);
    expect(report.unclassified).toHaveLength(1);
    expect(report.coherentCount).toBe(1);
  });
  it('REQ-UI-011 produces a manual Jira instruction when Azure DevOps is ahead', () => {
    const [row] = coherenceReport([pair('Done', 'In Progress')], dictionary).differences;
    expect(jiraInstruction(row!)).toBe('J-1: pasar de In Progress a In Review');
  });
  it('REQ-UI-011 no Jira instruction when Jira is ahead', () => {
    const [row] = coherenceReport([pair('Committed', 'In Review')], dictionary).differences;
    expect(jiraInstruction(row!)).toBeNull();
  });
});

describe('REQ-UI-011 explanation of a difference', () => {
  it('REQ-UI-011 says which side is ahead and what the other side should be', () => {
    const report = coherenceReport(
      [pair('Done', 'In Progress'), pair('Committed', 'In Review'), pair('X', 'In Review')],
      dictionary,
    );
    expect(explain(report.differences[0]!.comparison)).toBe(
      'Azure DevOps va por delante. A Jira le correspondería In Review.',
    );
    expect(explain(report.differences[1]!.comparison)).toBe(
      'Jira va por delante. A Azure DevOps le correspondería Done.',
    );
    expect(explain(report.unclassified[0]!.comparison)).toContain('«X» no está en el diccionario');
  });
});
