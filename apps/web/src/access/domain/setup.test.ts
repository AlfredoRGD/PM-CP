import { entraIdsProblems, isGuid, jiraTokenProblem } from './setup';

const GUID = '0f8fad5b-d9cb-469f-a165-70867728950e';

describe('REQ-ACC-001 connection setup validation', () => {
  it('REQ-ACC-001 accepts GUIDs and rejects anything else', () => {
    expect(isGuid(GUID)).toBe(true);
    expect(isGuid('airpricing')).toBe(false);
  });

  it('REQ-ACC-001 reports each wrong Entra identifier', () => {
    expect(entraIdsProblems({ tenantId: GUID, clientId: GUID })).toEqual({});
    expect(Object.keys(entraIdsProblems({ tenantId: 'x', clientId: GUID }))).toEqual(['tenantId']);
  });

  it('REQ-ACC-001 rejects an empty token or one with spaces', () => {
    expect(jiraTokenProblem('')).toBe('Pega el token.');
    expect(jiraTokenProblem('abc def')).toMatch(/espacios/);
    expect(jiraTokenProblem('demo-token-value')).toBeNull();
  });
});
