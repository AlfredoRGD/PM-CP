import { clone, delay } from '../../shared/infrastructure/delay';
import type { ConnectionsPort, SessionPort } from '../application/ports';
import type { Connection } from '../domain/connection';
import type { Session } from '../domain/session';

const DEMO_SESSION: Session = {
  displayName: 'Usuario de demostración',
  initials: 'UD',
  organization: 'Airplane Solutions',
  secondFactorDone: true,
};

/**
 * Demo session. With expireAfterMs, the session expires once that long after it is created
 * (scenario sesion-caduca), so the inline sign-in can be tried.
 */
export function createDemoSession(
  startSignedIn: boolean,
  { expireAfterMs }: { expireAfterMs?: number } = {},
): SessionPort {
  let session: Session | null = startSignedIn ? DEMO_SESSION : null;
  const listeners = new Set<() => void>();
  if (expireAfterMs !== undefined) {
    setTimeout(() => listeners.forEach((notify) => notify()), expireAfterMs);
  }
  return {
    onExpired: (listener) => {
      listeners.add(listener);
      return () => listeners.delete(listener);
    },
    current: () => delay(session, 50),
    signIn: async () => {
      session = DEMO_SESSION;
      return delay(session, 400);
    },
    signOut: async () => {
      session = null;
      await delay(undefined, 50);
    },
  };
}

const ADO_READ = {
  permission: 'Lectura',
  permissionDetail: 'Escritura solo al aplicar un plan',
} as const;

function seedConnections(jiraExpired: boolean): Connection[] {
  return [
    {
      id: 'ado-airpricing',
      system: 'Azure DevOps',
      scope: 'Organización airpricing',
      projects: ['CS Level (Rambla)', 'Operations'],
      accessMethod: 'Token de Microsoft Entra',
      accessDetail: 'Sale de tu sesión, dura una hora y se renueva solo',
      ...ADO_READ,
      status: 'connected',
      renewable: false,
    },
    {
      id: 'ado-iberiaexpress',
      system: 'Azure DevOps',
      scope: 'Organización Iberia Express',
      projects: ['I2', 'Airlines'],
      accessMethod: 'Token de Microsoft Entra, como invitado',
      accessDetail: 'Se pide aparte al directorio de Iberia Express',
      ...ADO_READ,
      status: 'unverified',
      renewable: false,
    },
    {
      id: 'jira-rambla',
      system: 'Jira',
      scope: 'Sitio del cliente, LEVEL',
      projects: ['Rambla'],
      accessMethod: 'Token de API de Atlassian',
      accessDetail: 'Guardado en el llavero de macOS · caduca el 31/03/2027 (ejemplo)',
      permission: 'Solo lectura',
      permissionDetail: 'La consola nunca escribe en Jira',
      status: jiraExpired ? 'expired' : 'connected',
      ...(jiraExpired ? { reason: 'Caducó el 01/12/2026. Crea uno nuevo y pégalo aquí.' } : {}),
      renewable: true,
    },
  ];
}

/** Demo: checking turns "por verificar" into "conectado"; an expired token stays expired. */
export function createDemoConnections(
  options: { jiraExpired: boolean },
  now: () => Date = () => new Date(),
): ConnectionsPort {
  const connections = seedConnections(options.jiraExpired);
  return {
    list: () => delay(clone(connections)),
    check: async (id) => {
      const index = connections.findIndex((c) => c.id === id);
      const current = connections[index];
      if (current === undefined) throw new Error(`Conexión desconocida: ${id}`);
      const updated: Connection =
        current.status === 'unverified' ? { ...current, status: 'connected' } : current;
      connections[index] = updated;
      return delay(clone(updated), 300);
    },
    // Demo: the token is dropped on purpose; only the moment of saving is kept.
    saveJiraToken: () => delay({ savedAt: now().toISOString() }),
    saveEntraIds: () => delay({ savedAt: now().toISOString() }),
  };
}
