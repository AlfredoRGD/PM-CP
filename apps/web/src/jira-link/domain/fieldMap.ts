import type { Tone } from '../../shared/domain/tone';

export type Situation =
  'same' | 'converted' | 'table' | 'divergent' | 'no-equivalent' | 'undecided';

export interface FieldMapping {
  readonly concept: string;
  readonly ado: string;
  readonly adoNote?: string;
  readonly jira: string;
  readonly jiraNote?: string;
  readonly conversion: string;
  readonly situation: Situation;
}

export interface ValueRow {
  readonly jira: string;
  readonly ado: string;
  readonly note?: string;
}

export interface FieldMap {
  readonly fields: readonly FieldMapping[];
  readonly priority: readonly ValueRow[];
  readonly types: readonly ValueRow[];
}

const SITUATION_VIEW: Record<Situation, { tone: Tone; label: string }> = {
  same: { tone: 'success', label: 'Igual' },
  converted: { tone: 'info', label: 'Con conversión' },
  table: { tone: 'brand', label: 'Con tabla' },
  divergent: { tone: 'warning', label: 'Divergente' },
  'no-equivalent': { tone: 'neutral', label: 'Sin equivalente' },
  undecided: { tone: 'danger', label: 'Por decidir' },
};

export function situationView(situation: Situation): { tone: Tone; label: string } {
  return SITUATION_VIEW[situation];
}

export function pendingDecisions(map: FieldMap): number {
  return map.fields.filter((f) => f.situation === 'undecided').length;
}
