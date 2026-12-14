import openapi from '../../../../../docs/api/openapi.json';
import generated from './types.generated.ts?raw';
import { generateClient, type OpenApiDocument } from './generate';

const doc: OpenApiDocument = openapi as OpenApiDocument;

describe('REQ-API-012 the client types come from the contract document', () => {
  it('REQ-API-012 the committed client equals the one generated from the contract', () => {
    expect(generated).toBe(generateClient(doc));
  });
  it('REQ-API-012 a route changed without regenerating fails, naming it', () => {
    const moved: OpenApiDocument = {
      ...doc,
      paths: {
        ...doc.paths,
        '/portfolio/moved': { get: { operationId: 'portfolio.listProjects' } },
      },
    };
    expect(generateClient(moved)).not.toBe(generated);
    expect(generateClient(moved)).toContain(
      "'portfolio.listProjects': ['GET', '/portfolio/moved']",
    );
  });
  it('REQ-API-012 every schema becomes a type', () => {
    expect(generated).toContain('export type Project =');
    expect(generated).toContain('export type SessionOpened = Session &');
  });
});
