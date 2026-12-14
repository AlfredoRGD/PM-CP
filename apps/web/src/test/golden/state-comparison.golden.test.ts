import golden from '../../../../../docs/golden/state-comparison.json';
import {
  compareStates,
  type Comparison,
  type StateDictionary,
} from '../../jira-link/domain/dictionary';

const dictionary = golden.dictionary as StateDictionary;

/** The language-neutral shape the golden file records for each comparison. */
function outcome(c: Comparison) {
  switch (c.kind) {
    case 'coherent':
      return { kind: c.kind, meaning: c.meaning.id };
    case 'unclassified':
      return { kind: c.kind, side: c.side, state: c.state };
    case 'ado-ahead':
      return { kind: c.kind, target: c.jiraTarget };
    case 'jira-ahead':
      return { kind: c.kind, target: c.adoTarget };
  }
}

describe('REQ-API-004 golden cases · state comparison', () => {
  for (const { name, input, expected } of golden.cases) {
    it(`REQ-API-004 ${name}`, () => {
      expect(outcome(compareStates(dictionary, input.ado, input.jira))).toEqual(expected);
    });
  }
});
