/** Identifiers of the Microsoft Entra app registration for one Azure DevOps organisation. Not secret. */
export interface EntraIds {
  readonly tenantId: string;
  readonly clientId: string;
}

/** What the console keeps after saving a secret: when, never the secret itself (REQ-ACC-001). */
export interface SecretReceipt {
  readonly savedAt: string;
}

const GUID = /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i;

export function isGuid(value: string): boolean {
  return GUID.test(value.trim());
}

/** Field-level problems, in Spanish for the form; empty when the ids can be saved. */
export function entraIdsProblems(ids: EntraIds): Partial<Record<keyof EntraIds, string>> {
  const problems: Partial<Record<keyof EntraIds, string>> = {};
  if (!isGuid(ids.tenantId)) problems.tenantId = 'Debe ser un identificador de directorio (GUID).';
  if (!isGuid(ids.clientId)) problems.clientId = 'Debe ser un identificador de aplicación (GUID).';
  return problems;
}

/** A token is pasted as one word; spaces mean something else was copied with it. */
export function jiraTokenProblem(token: string): string | null {
  if (token.trim() === '') return 'Pega el token.';
  if (/\s/.test(token.trim())) return 'El token no lleva espacios; revisa lo que has copiado.';
  return null;
}
