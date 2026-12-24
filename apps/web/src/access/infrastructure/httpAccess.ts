import { ApiError, segment, type HttpClient } from '../../shared/infrastructure/http';
import type { SessionOpened } from '../../app/api-client/types.generated';
import type { ConnectionsPort, SessionPort } from '../application/ports';
import type { Session } from '../domain/session';

const UNAUTHORIZED = 401;
// Supuesto (REQ-AUT-014): the API answers a cancelled real sign-in with 409 and one the browser
// left unanswered with 504 (adopm_api.session_routes); each gets its own message.
const SIGN_IN_MESSAGES: Readonly<Record<number, string>> = {
  409: 'Has cancelado el inicio de sesión en el navegador.',
  504: 'El navegador no respondió a tiempo.',
};

function signInFailure(error: unknown): unknown {
  const message = error instanceof ApiError ? SIGN_IN_MESSAGES[error.status] : undefined;
  return message === undefined ? error : new Error(message);
}

export function createHttpSession(http: HttpClient): SessionPort {
  // The session opened in this tab. A 401 after it means expiry, which the dialog resolves in
  // place (REQ-AUT-015); before it, a 401 simply means there is no session yet.
  let opened: Session | null = null;
  return {
    current: () =>
      http.get<Session>('/session').catch((error: unknown) => {
        if (error instanceof ApiError && error.status === UNAUTHORIZED) return opened;
        throw error;
      }),
    signIn: async () => {
      const answer = await http.send<SessionOpened>('POST', '/session').catch((error) => {
        throw signInFailure(error);
      });
      const { sessionToken, ...session } = answer;
      http.setSessionToken(sessionToken ?? null);
      opened = session;
      return session;
    },
    signOut: async () => {
      try {
        await http.send('DELETE', '/session');
      } finally {
        http.setSessionToken(null);
        opened = null;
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
