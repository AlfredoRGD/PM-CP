import { Button, Field, Input, Select } from '@fluentui/react-components';
import { useMutation } from '@tanstack/react-query';
import { useState } from 'react';
import { entraIdsProblems, jiraTokenProblem, type SecretReceipt } from '../domain/setup';
import { useConnectionsPort } from './ports';

const ORGANIZATIONS = ['airpricing', 'Iberia Express'] as const;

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
  const [organization, setOrganization] = useState<string>(ORGANIZATIONS[0]);
  const [ids, setIds] = useState({ tenantId: '', clientId: '' });
  const [touched, setTouched] = useState(false);
  const problems = entraIdsProblems(ids);
  const save = useMutation({ mutationFn: () => port.saveEntraIds(organization, ids) });
  const submit = () => {
    setTouched(true);
    if (Object.keys(problems).length === 0) save.mutate();
  };
  return (
    <form className="card stack" aria-label="Microsoft Entra" onSubmit={(e) => e.preventDefault()}>
      <span className="strong">Microsoft Entra · Azure DevOps</span>
      <Field label="Organización">
        <Select value={organization} onChange={(_, d) => setOrganization(d.value)}>
          {ORGANIZATIONS.map((o) => (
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
        <Button appearance="primary" onClick={submit} disabled={save.isPending}>
          Guardar identificadores
        </Button>
        {save.data && <span role="status">{savedLabel(save.data)}</span>}
      </div>
    </form>
  );
}

function JiraTokenForm() {
  const port = useConnectionsPort();
  const [token, setToken] = useState('');
  const [problem, setProblem] = useState<string | null>(null);
  const save = useMutation({
    mutationFn: (value: string) => port.saveJiraToken(value),
    // Forget the token as soon as it has been handed over.
    onSettled: () => setToken(''),
  });
  const submit = () => {
    const found = jiraTokenProblem(token);
    setProblem(found);
    if (found === null) save.mutate(token.trim());
  };
  return (
    <form className="card stack" aria-label="Token de Jira" onSubmit={(e) => e.preventDefault()}>
      <span className="strong">Jira · Rambla (solo lectura)</span>
      <Field
        label="Token de API de Atlassian"
        hint="Se guarda en el llavero de macOS. Después no se vuelve a mostrar."
        validationMessage={problem}
      >
        <Input
          type="password"
          autoComplete="off"
          value={token}
          onChange={(_, d) => setToken(d.value)}
        />
      </Field>
      <div className="row">
        <Button appearance="primary" onClick={submit} disabled={save.isPending}>
          Guardar token
        </Button>
        {save.data && <span role="status">{savedLabel(save.data)}</span>}
      </div>
    </form>
  );
}
