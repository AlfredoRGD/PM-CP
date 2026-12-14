import type { Tone } from '../../shared/domain/tone';

export type ConnectionStatus = 'connected' | 'unverified' | 'expired' | 'denied' | 'offline';

export interface Connection {
  readonly id: string;
  readonly system: 'Azure DevOps' | 'Jira';
  readonly scope: string;
  readonly projects: readonly string[];
  readonly accessMethod: string;
  readonly accessDetail: string;
  readonly permission: string;
  readonly permissionDetail: string;
  readonly status: ConnectionStatus;
  /** Human-readable reason when the connection is not usable. */
  readonly reason?: string;
  readonly renewable: boolean;
}

const STATUS_VIEW: Record<ConnectionStatus, { tone: Tone; label: string }> = {
  connected: { tone: 'success', label: 'Conectado' },
  unverified: { tone: 'warning', label: 'Por verificar' },
  expired: { tone: 'danger', label: 'Token caducado' },
  denied: { tone: 'danger', label: 'Sin permiso' },
  offline: { tone: 'danger', label: 'Sin respuesta' },
};

export function connectionStatusView(status: ConnectionStatus): { tone: Tone; label: string } {
  return STATUS_VIEW[status];
}

/** An operation may start only when every connection it needs is usable. */
export function isUsable(connection: Connection): boolean {
  return connection.status === 'connected';
}

export function allUsable(connections: readonly Connection[]): boolean {
  return connections.every(isUsable);
}
