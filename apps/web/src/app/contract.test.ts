import openapi from '../../../../docs/api/openapi.json';
import { driftProblems, safetyProblems, type ApiDocument } from './contract';

const doc: ApiDocument = openapi;
const ok = { responses: {} };
const withPath = (path: string, methods: ApiDocument['paths'][string]): ApiDocument => ({
  paths: { ...doc.paths, [path]: methods },
});

describe('REQ-API-002 the contract document matches the ports', () => {
  it('REQ-API-002 every port method has exactly one documented operation', () => {
    expect(driftProblems(doc)).toEqual([]);
  });
  it('REQ-API-002 a port method with no operation fails, naming it', () => {
    const paths = Object.fromEntries(
      Object.entries(doc.paths).filter(([path]) => path !== '/portfolio/projects'),
    );
    expect(driftProblems({ paths })).toEqual(['portfolio.listProjects is not documented']);
  });
  it('REQ-API-002 an operation documented twice fails, naming it', () => {
    const twice = withPath('/portfolio/again', {
      get: { ...ok, operationId: 'portfolio.listProjects' },
    });
    expect(driftProblems(twice)).toEqual(['portfolio.listProjects is documented twice']);
  });
  it('REQ-API-002 an operation no port uses fails, naming it', () => {
    const extra = withPath('/portfolio/extra', { get: { ...ok, operationId: 'portfolio.extra' } });
    expect(driftProblems(extra)).toEqual(['portfolio.extra has no port method']);
  });
});

describe('REQ-API-003 the contract never writes to Jira or to Azure DevOps outside plans', () => {
  it('REQ-API-003 the document passes the safety check', () => {
    expect(safetyProblems(doc)).toEqual([]);
  });
  it('REQ-API-003 a non-GET operation under a Jira path fails', () => {
    const bad = withPath('/jira/issues/{key}', { put: { ...ok, operationId: 'jira-link.x' } });
    expect(safetyProblems(bad)).toEqual([
      'PUT /jira/issues/{key} writes outside the allowed paths',
    ]);
  });
  it('REQ-API-003 a non-GET Azure DevOps operation outside plans fails', () => {
    const bad = withPath('/sprint/{project}/move', { post: { ...ok, operationId: 'sprint.x' } });
    expect(safetyProblems(bad)).toEqual([
      'POST /sprint/{project}/move writes outside the allowed paths',
    ]);
  });
});
