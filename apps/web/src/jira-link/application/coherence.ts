import { compareStates, type Comparison, type StateDictionary } from '../domain/dictionary';

const NO_EQUIVALENT = 'un estado sin equivalente';
import type { LinkedPairStates } from './ports';

export interface CoherenceRow {
  readonly pair: LinkedPairStates;
  readonly comparison: Comparison;
}

export interface CoherenceReport {
  readonly differences: readonly CoherenceRow[];
  readonly unclassified: readonly CoherenceRow[];
  readonly coherentCount: number;
}

/** Use case: which linked pairs do not mean the same on both sides (REQ-UI-011). */
export function coherenceReport(
  pairs: readonly LinkedPairStates[],
  dictionary: StateDictionary,
): CoherenceReport {
  const rows = pairs.map((pair) => ({
    pair,
    comparison: compareStates(dictionary, pair.adoState, pair.jiraState),
  }));
  return {
    differences: rows.filter(
      (r) => r.comparison.kind === 'ado-ahead' || r.comparison.kind === 'jira-ahead',
    ),
    unclassified: rows.filter((r) => r.comparison.kind === 'unclassified'),
    coherentCount: rows.filter((r) => r.comparison.kind === 'coherent').length,
  };
}

/** Manual instruction for Jira: the console never writes there. */
export function jiraInstruction(row: CoherenceRow): string | null {
  const c = row.comparison;
  if (c.kind !== 'ado-ahead' || c.jiraTarget === null) return null;
  return `${row.pair.jiraKey}: pasar de ${row.pair.jiraState} a ${c.jiraTarget}`;
}

/** One-sentence reading of a comparison for the coherence table. */
export function explain(comparison: Comparison): string {
  switch (comparison.kind) {
    case 'coherent':
      return `Significan lo mismo: ${comparison.meaning.label}.`;
    case 'ado-ahead':
      return `Azure DevOps va por delante. A Jira le correspondería ${comparison.jiraTarget ?? NO_EQUIVALENT}.`;
    case 'jira-ahead':
      return `Jira va por delante. A Azure DevOps le correspondería ${comparison.adoTarget ?? NO_EQUIVALENT}.`;
    case 'unclassified':
      return `«${comparison.state}» no está en el diccionario. No se puede comparar hasta clasificarlo.`;
  }
}
