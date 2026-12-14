import type { OperationId } from './plan';

export interface AuditEntry {
  readonly id: string;
  readonly at: string;
  readonly operation: OperationId;
  readonly project: string;
  readonly changes: number;
  readonly applied: number;
  readonly rejected: number;
  readonly rejectionReason?: string;
}

export type AuditOutcome = 'verified' | 'partial';

export function outcomeOf(entry: AuditEntry): AuditOutcome {
  return entry.rejected === 0 && entry.applied === entry.changes ? 'verified' : 'partial';
}

export function outcomeLabel(entry: AuditEntry): string {
  return outcomeOf(entry) === 'verified'
    ? `Verificado ${entry.applied} de ${entry.changes}`
    : `${entry.applied} aplicados, ${entry.rejected} rechazado${entry.rejected === 1 ? '' : 's'}`;
}
