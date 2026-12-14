import { Button, Field, Input, Select } from '@fluentui/react-components';
import { useMutation, useQuery } from '@tanstack/react-query';
import { useState } from 'react';
import { entraIdsProblems, jiraTokenProblem, type SecretReceipt } from '../domain/setup';
import { useConnectionsPort } from './ports';

function savedLabel(receipt: SecretReceipt): string {
  const date = new Date(receipt.savedAt);
  return `Guardado el ${date.toLocaleDateString('es-ES')} a las ${date.toLocaleTimeString('es-ES', { hour: '2-digit', minute: '2-digit' })}`;
}

/** Sets up the accesses. Secrets go straight to the port; the screen never shows them again. */
export function ConnectionSetup() {
  return (
    <section className="section" aria-labelledby="setup">
      <h2 id="setup" className="h2">
        Dar de alta o renovar un acceso
      </h2>
      <div className="grid">
        <EntraForm />
        <JiraTokenForm />
      </div>
    </section>
  );
}

function EntraForm() {
  const port = useConnectionsPort();
  const connections = useQuery({ queryKey: ['connections'], queryFn: () => port.list() });
  const organizations = (connections.data ?? [])
    .filter((c) => c.system === 'Azure DevOps')
    .map((c) => c.scope);
  const [chosen, setOrganization] = useState<string | null>(null);
  const organization = chosen ?? organizations[0] ?? '';
  const [ids, setIds] = useState({ tenantId: '', clientId: '' });
  const [touched, setTouched] = useState(false);
  const problems = entraIdsProblems(ids);
  const save = useMutation({ mutationFn: () => port.saveEntraIds(organization, ids) });
  const submit = () => {
    setTouched(true);
    if (Object.keys(problems).length === 0) save.mutate();
  };
  return (
    <form
      className="card stack"
      aria-label="Microsoft Entra"
      onSubmit={(e) => {
        e.preventDefault();
        submit();
      }}
    >
      <span className="strong">Microsoft Entra · Azure DevOps</span>
      <Field label="Organización">
        <Select value={organization} onChange={(_, d) => setOrganization(d.value)}>
          {organizations.map((o) => (
            <option key={o}>{o}</option>
          ))}
        </Select>
      </Field>
      <Field
        label="Id. del directorio (tenant)"
        validationMessage={touched ? (problems.tenantId ?? null) : null}
      >
        <Input value={ids.tenantId} onChange={(_, d) => setIds({ ...ids, tenantId: d.value })} />
      </Field>
      <Field
        label="Id. de la aplicación (cliente)"
        validationMessage={touched ? (problems.clientId ?? null) : null}
      >
        <Input value={ids.clientId} onChange={(_, d) => setIds({ ...ids, clientId: d.value })} />
      </Field>
      <div className="row">
        <Button type="submit" appearance="primary" disabled={save.isPending}>
          Guardar identificadores
        </Button>
        <span role="status">{save.data ? savedLabel(save.data) : ''}</span>
      </div>
    </form>
  );
}

function JiraTokenForm() {
  const port = useConnectionsPort();
  const [token, setToken] = useState('');
  const [problem, setProblem] = useState<string | null>(null);
  // The token travels in a closure, never as mutation variables, so the query cache never holds it.
  const save = useMutation({
    mutationFn: () => port.saveJiraToken(token.trim()),
    onSettled: () => setToken(''),
  });
  const submit = () => {
    const found = jiraTokenProblem(token);
    setProblem(found);
    if (found === null) save.mutate();
  };
  return (
    <form
      className="card stack"
      aria-label="Token de Jira"
      onSubmit={(e) => {
        e.preventDefault();
        submit();
      }}
    >
      <span className="strong">Jira · Rambla (solo lectura)</span>
      <Field
        label="Token de API de Atlassian"
        hint="Se guarda en el llavero de macOS (en modo demostración se descarta). No se vuelve a mostrar."
        validationMessage={problem}
      >
        <Input
          type="password"
          // Keep password managers from offering to store the token in the browser.
          autoComplete="new-password"
          data-1p-ignore
          data-lpignore="true"
          value={token}
          onChange={(_, d) => setToken(d.value)}
        />
      </Field>
      <div className="row">
        <Button type="submit" appearance="primary" disabled={save.isPending}>
          Guardar token
        </Button>
        <span role="status">{save.data ? savedLabel(save.data) : ''}</span>
      </div>
    </form>
  );
}
