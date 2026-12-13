/**
 * State dictionary: each Azure DevOps state and each Jira state maps to one common meaning.
 * Meanings are ordered by progress. Coherence is computed with this table and nothing else.
 */
export type Side = 'ado' | 'jira';
export type DoneFor = 'none' | 'team' | 'both' | 'not-applicable';
export type PairKind = 'pbi-story' | 'bug-bug' | 'task-subtask';

export const PAIR_KIND_LABEL: Record<PairKind, string> = {
  'pbi-story': 'PBI ↔ Historia',
  'bug-bug': 'Bug ↔ Bug',
  'task-subtask': 'Tarea ↔ Subtarea',
};

export interface StateMeaning {
  readonly id: string;
  readonly label: string;
  readonly ado: readonly string[];
  readonly jira: readonly string[];
  readonly description: string;
  readonly doneFor: DoneFor;
  /** Withdrawn work (e.g. Removed) is outside the progress order. */
  readonly terminalWithdrawn?: boolean;
}

export interface UnclassifiedState {
  readonly side: Side;
  readonly state: string;
  readonly usedByLinkedItems: number;
}

export interface StateDictionary {
  readonly pairKind: PairKind;
  readonly meanings: readonly StateMeaning[];
  readonly unclassified: readonly UnclassifiedState[];
}

export type Comparison =
  | { readonly kind: 'coherent'; readonly meaning: StateMeaning }
  | { readonly kind: 'unclassified'; readonly side: Side; readonly state: string }
  | {
      readonly kind: 'ado-ahead';
      readonly ado: StateMeaning;
      readonly jira: StateMeaning;
      readonly jiraTarget: string | null;
    }
  | {
      readonly kind: 'jira-ahead';
      readonly ado: StateMeaning;
      readonly jira: StateMeaning;
      readonly adoTarget: string | null;
    };

export function meaningOf(
  dictionary: StateDictionary,
  side: Side,
  state: string,
): StateMeaning | null {
  return dictionary.meanings.find((m) => m[side].includes(state)) ?? null;
}

/** Compares the two sides of a linked pair. Never guesses: an unknown state blocks comparison. */
export function compareStates(
  dictionary: StateDictionary,
  adoState: string,
  jiraState: string,
): Comparison {
  const ado = meaningOf(dictionary, 'ado', adoState);
  if (ado === null) return { kind: 'unclassified', side: 'ado', state: adoState };
  const jira = meaningOf(dictionary, 'jira', jiraState);
  if (jira === null) return { kind: 'unclassified', side: 'jira', state: jiraState };
  if (ado.id === jira.id) return { kind: 'coherent', meaning: ado };
  const order = (m: StateMeaning) => dictionary.meanings.indexOf(m);
  return order(ado) > order(jira)
    ? { kind: 'ado-ahead', ado, jira, jiraTarget: ado.jira[0] ?? null }
    : { kind: 'jira-ahead', ado, jira, adoTarget: jira.ado[0] ?? null };
}

/** Assigns an unclassified state to a meaning; returns a new dictionary (immutable). */
export function classify(
  dictionary: StateDictionary,
  state: UnclassifiedState,
  meaningId: string,
): StateDictionary {
  return {
    ...dictionary,
    meanings: dictionary.meanings.map((m) =>
      m.id === meaningId ? { ...m, [state.side]: [...m[state.side], state.state] } : m,
    ),
    unclassified: dictionary.unclassified.filter(
      (u) => !(u.side === state.side && u.state === state.state),
    ),
  };
}
