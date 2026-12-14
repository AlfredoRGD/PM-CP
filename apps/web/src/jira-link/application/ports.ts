import type { PairKind, StateDictionary } from '../domain/dictionary';
import type { FieldMap } from '../domain/fieldMap';
import type { MatchingOverview } from '../domain/pairs';

export type CoherenceScope = 'current-sprint' | 'all-open';

export interface LinkedPairStates {
  readonly title: string;
  readonly jiraKey: string;
  readonly adoId: number;
  readonly adoState: string;
  readonly jiraState: string;
}

/** CS Level ↔ Rambla only. Jira is read-only: nothing here writes to Jira. */
export interface JiraLinkPort {
  matching(): Promise<MatchingOverview>;
  linkedPairs(scope: CoherenceScope): Promise<readonly LinkedPairStates[]>;
  dictionary(kind: PairKind): Promise<StateDictionary>;
  saveDictionary(dictionary: StateDictionary): Promise<StateDictionary>;
  fieldMap(): Promise<FieldMap>;
}
