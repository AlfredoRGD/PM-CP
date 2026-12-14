import type { Tone } from '../domain/tone';

export type { Tone };

export function StatusChip({ tone = 'neutral', label }: { tone?: Tone; label: string }) {
  return (
    <span className="chip" data-tone={tone}>
      <span className="chip-dot" aria-hidden="true" />
      {label}
    </span>
  );
}
