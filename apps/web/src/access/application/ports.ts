import type { Connection } from '../domain/connection';
import type { EntraIds, SecretReceipt } from '../domain/setup';
import type { Session } from '../domain/session';

/** Sign-in with Microsoft Entra (SSO + MFA handled by the organisation, never by the console). */
export interface SessionPort {
  current(): Promise<Session | null>;
  signIn(): Promise<Session>;
  signOut(): Promise<void>;
  /** Notifies when the session expires while a screen is open (REQ-ACC-002). Returns unsubscribe. */
  onExpired(listener: () => void): () => void;
}

/** Accesses hanging from the session: one per Azure DevOps organisation plus Jira (read-only). */
export interface ConnectionsPort {
  list(): Promise<readonly Connection[]>;
  check(connectionId: string): Promise<Connection>;
  /** Hands the Jira token to the OS keychain. The result never contains the token (REQ-ACC-001). */
  saveJiraToken(token: string): Promise<SecretReceipt>;
  saveEntraIds(organization: string, ids: EntraIds): Promise<SecretReceipt>;
}
