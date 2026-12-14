import { segment, type HttpClient } from '../../shared/infrastructure/http';
import type { ConnectionsPort, SessionPort } from '../application/ports';

export function createHttpSession(http: HttpClient): SessionPort {
  return {
    current: () => http.get('/session'),
    signIn: () => http.send('POST', '/session'),
    signOut: () => http.send('DELETE', '/session'),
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
