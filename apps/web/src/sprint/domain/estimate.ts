/** Minimum number of similar closed tasks for an estimate to count as supported. */
export const MIN_REFERENCES = 2;

export function median(values: readonly number[]): number | null {
  if (values.length === 0) return null;
  const sorted = [...values].sort((a, b) => a - b);
  const mid = Math.floor(sorted.length / 2);
  const upper = sorted[mid];
  const lower = sorted[mid - 1];
  if (upper === undefined) return null;
  return sorted.length % 2 === 1 || lower === undefined ? upper : (lower + upper) / 2;
}

export interface Estimate {
  readonly hours: number | null;
  readonly supported: boolean;
  readonly references: readonly number[];
}

/** Proposed hours = median of similar closed tasks; fewer than two references means "sin apoyo". */
export function estimateFrom(references: readonly number[]): Estimate {
  return { hours: median(references), supported: references.length >= MIN_REFERENCES, references };
}
