import { ApiError, segment, type HttpClient } from '../../shared/infrastructure/http';
import type { SessionOpened } from '../../app/api-client/types.generated';
import type { ConnectionsPort, SessionPort } from '../application/ports';
import type { Session } from '../domain/session';

const UNAUTHORIZED = 401;

export function createHttpSession(http: HttpClient): SessionPort {
  return {
    // Without a valid session token the API answers 401: there is simply no session yet.
    current: () =>
      http.get<Session>('/session').catch((error: unknown) => {
        if (error instanceof ApiError && error.status === UNAUTHORIZED) return null;
        throw error;
      }),
    signIn: async () => {
      const { sessionToken, ...session } = await http.send<SessionOpened>('POST', '/session');
      http.setSessionToken(sessionToken ?? null);
      return session;
    },
    signOut: async () => {
      try {
        await http.send('DELETE', '/session');
      } finally {
        http.setSessionToken(null);
      }
    },
    onExpired: (listener) => http.onUnauthorized(listener),
  };
}

export function createHttpConnections(http: HttpClient): ConnectionsPort {
  return {
    list: () => http.get('/connections'),
    check: (id) => http.send('POST', `/connections/${segment(id)}/check`),
    saveJiraToken: (token) => http.send('PUT', '/connections/jira/token', { token }),
    saveEntraIds: (organization, ids) =>
      http.send('PUT', `/connections/${segment(organization)}/entra`, ids),
  };
}
