export interface Candidate {
  readonly id: string;
  readonly title: string;
  readonly type: string;
  readonly reference: string;
  /** Priority on the ordering side (Jira for CS Level); null for internal work. */
  readonly priority: string | null;
  readonly estimateHours: number;
  readonly internal: boolean;
}

export type Fit = 'in' | 'no-fit' | 'decide' | 'out';

export interface ComposedRow {
  readonly candidate: Candidate;
  readonly order: number;
  readonly selected: boolean;
  readonly fit: Fit;
  /** Selected hours up to and including this row if it is (or were) selected. */
  readonly cumulativeHours: number;
}

export interface Composition {
  readonly rows: readonly ComposedRow[];
  readonly selectedHours: number;
  readonly marginHours: number;
}

/**
 * Greedy cut in priority order against free hours. Internal work is never auto-selected ("decide").
 * Manual overrides win over the default and the cumulative is recalculated.
 */
export function compose(
  candidates: readonly Candidate[],
  freeHours: number,
  overrides: ReadonlyMap<string, boolean> = new Map(),
): Composition {
  let selectedHours = 0;
  const rows = candidates.map((candidate, index): ComposedRow => {
    const ifSelected = selectedHours + candidate.estimateHours;
    const fits = ifSelected <= freeHours;
    const byDefault = !candidate.internal && fits;
    const selected = overrides.get(candidate.id) ?? byDefault;
    if (selected) selectedHours = ifSelected;
    return {
      candidate,
      order: index + 1,
      selected,
      fit: fitOf(candidate, selected, fits),
      cumulativeHours: ifSelected,
    };
  });
  return { rows, selectedHours, marginHours: freeHours - selectedHours };
}

function fitOf(candidate: Candidate, selected: boolean, fits: boolean): Fit {
  if (selected) return 'in';
  if (candidate.internal) return 'decide';
  return fits ? 'out' : 'no-fit';
}
