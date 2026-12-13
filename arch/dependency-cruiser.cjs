/**
 * Fitness functions for the dependency rule (HARNESS G3). Read-only for agents.
 * Layers per bounded context under apps/web/src/<context>/:
 *   domain  <-  application  <-  ui (adapters)      infrastructure implements application ports
 * Only the composition root (apps/web/src/main.tsx, apps/web/src/app/) wires infrastructure.
 */
const SRC = '^apps/web/src/';
const CTX = '(access|portfolio|jira-link|sprint|delivery|change-plan)';
module.exports = {
  forbidden: [
    {
      name: 'domain-is-pure',
      severity: 'error',
      comment: 'domain imports only its own domain (or shared/domain) and no npm packages',
      from: { path: `${SRC}${CTX}/domain/` },
      to: { pathNot: [`${SRC}$1/domain/`, `${SRC}shared/domain/`] },
    },
    {
      name: 'application-only-domain',
      severity: 'error',
      from: { path: `${SRC}${CTX}/application/` },
      to: {
        path: [
          `${SRC}[^/]+/(ui|infrastructure)/`,
          `${SRC}app/`,
          '(^|/)node_modules/(react|react-dom|@fluentui|react-router|@tanstack)/',
        ],
      },
    },
    {
      name: 'ui-not-infrastructure',
      severity: 'error',
      comment: 'UI talks to ports, never to a concrete adapter',
      from: { path: `${SRC}${CTX}/ui/` },
      to: { path: `${SRC}[^/]+/infrastructure/` },
    },
    {
      name: 'infrastructure-only-via-composition-root',
      severity: 'error',
      from: {
        path: SRC,
        pathNot: [
          `${SRC}main\\.tsx$`,
          `${SRC}app/`,
          `${SRC}[^/]+/infrastructure/`,
          '\\.test\\.tsx?$',
          `${SRC}test/`,
        ],
      },
      to: { path: `${SRC}[^/]+/infrastructure/` },
    },
    {
      name: 'no-cross-context-import',
      severity: 'error',
      comment: 'contexts integrate only through <context>/published or shared/',
      from: { path: `${SRC}${CTX}/` },
      to: { path: `${SRC}${CTX}/`, pathNot: [`${SRC}$1/`, `${SRC}[^/]+/published/`] },
    },
    {
      name: 'shared-is-context-free',
      severity: 'error',
      from: { path: `${SRC}shared/` },
      to: { path: `${SRC}${CTX}/` },
    },
    { name: 'no-circular', severity: 'error', from: {}, to: { circular: true } },
  ],
  options: {
    tsPreCompilationDeps: true,
    tsConfig: { fileName: 'apps/web/tsconfig.json' },
    doNotFollow: { path: 'node_modules' },
  },
};
