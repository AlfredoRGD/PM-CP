import { Button, Checkbox, Field, Select } from '@fluentui/react-components';
import { useQuery } from '@tanstack/react-query';
import { useState } from 'react';
import { Link } from 'react-router';
import { useRequestPlan } from '../../change-plan/published/useRequestPlan';
import { AsyncView, EmptyState } from '../../shared/ui/AsyncView';
import { PageHeader } from '../../shared/ui/PageHeader';
import { ROUTES } from '../../shared/ui/routes';
import { StatusChip } from '../../shared/ui/StatusChip';
import {
  coherenceReport,
  explain,
  jiraInstruction,
  type CoherenceReport,
  type CoherenceRow,
} from '../application/coherence';
import type { CoherenceScope } from '../application/ports';
import { meaningOf, type StateDictionary } from '../domain/dictionary';
import { useJiraLinkPort } from './ports';

export function CoherencePage() {
  const port = useJiraLinkPort();
  const [scope, setScope] = useState<CoherenceScope>('current-sprint');
  const pairs = useQuery({
    queryKey: ['linked-pairs', scope],
    queryFn: () => port.linkedPairs(scope),
  });
  const dictionary = useQuery({
    queryKey: ['dictionary', 'pbi-story'],
    queryFn: () => port.dictionary('pbi-story'),
  });
  const both = {
    ...pairs,
    isPending: pairs.isPending || dictionary.isPending,
    isError: pairs.isError || dictionary.isError,
    error: pairs.error ?? dictionary.error,
    data:
      pairs.data && dictionary.data
        ? { pairs: pairs.data, dictionary: dictionary.data }
        : undefined,
  };
  return (
    <>
      <PageHeader
        title="Coherencia de estados"
        description={
          <>
            Para cada pareja enlazada se traduce el estado de cada lado con el{' '}
            <Link to={ROUTES.stateDictionary}>diccionario</Link>. Aquí salen solo las que no
            significan lo mismo.
          </>
        }
      />
      <div className="row">
        <Field label="Alcance">
          <Select value={scope} onChange={(_, d) => setScope(d.value as CoherenceScope)}>
            <option value="current-sprint">Sprint en curso</option>
            <option value="all-open">Todo lo abierto</option>
          </Select>
        </Field>
        <Button onClick={() => void pairs.refetch()} style={{ alignSelf: 'flex-end' }}>
          Volver a comprobar
        </Button>
      </div>
      <AsyncView query={both}>
        {({ pairs: list, dictionary: dict }) => (
          <Coherence report={coherenceReport(list, dict)} dictionary={dict} />
        )}
      </AsyncView>
    </>
  );
}

function Coherence({
  report,
  dictionary,
}: {
  report: CoherenceReport;
  dictionary: StateDictionary;
}) {
  const [toDeployed, setToDeployed] = useState<ReadonlySet<number>>(new Set());
  const [forJira, setForJira] = useState<readonly string[]>([]);
  const [copied, setCopied] = useState(false);
  const requestPlan = useRequestPlan();
  const rows = [...report.differences, ...report.unclassified];
  const toggleDeployed = (id: number) => {
    const next = new Set(toDeployed);
    if (next.has(id)) next.delete(id);
    else next.add(id);
    setToDeployed(next);
  };
  const noteForJira = (text: string) =>
    setForJira(forJira.includes(text) ? forJira : [...forJira, text]);
  const copy = async () => {
    await navigator.clipboard?.writeText(forJira.join('\n'));
    setCopied(true);
  };

  if (rows.length === 0)
    return (
      <EmptyState
        text={`Las ${report.coherentCount} parejas enlazadas significan lo mismo en los dos lados.`}
      />
    );

  return (
    <>
      <div className="row">
        <StatusChip tone="warning" label={`${report.differences.length} diferencias`} />
        {report.unclassified.length > 0 && (
          <StatusChip tone="danger" label={`${report.unclassified.length} sin comparar`} />
        )}
        <StatusChip tone="success" label={`${report.coherentCount} coherentes`} />
      </div>
      <div className="table-wrap">
        <table className="table" aria-label="Diferencias de estado">
          <thead>
            <tr>
              {['Pareja', 'Azure DevOps', 'Jira', 'Según el diccionario', 'Resolver'].map((h) => (
                <th key={h} scope="col">
                  {h}
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            {rows.map((row) => (
              <CoherenceTableRow
                key={row.pair.jiraKey}
                row={row}
                dictionary={dictionary}
                deployed={toDeployed.has(row.pair.adoId)}
                onToggleDeployed={toggleDeployed}
                onNoteForJira={noteForJira}
              />
            ))}
          </tbody>
        </table>
      </div>
      <div className="split">
        <section className="panel" aria-labelledby="ado-changes">
          <h2 id="ado-changes" className="h2">
            Cambios para Azure DevOps
          </h2>
          <span>
            {toDeployed.size === 0
              ? 'Ningún cambio elegido.'
              : `${toDeployed.size} cambio${toDeployed.size === 1 ? '' : 's'} elegido${toDeployed.size === 1 ? '' : 's'}: pasa${toDeployed.size === 1 ? '' : 'n'} a Deployed.`}{' '}
            No se envía nada hasta que revises el plan.
          </span>
          <div>
            <Button
              appearance="primary"
              disabled={toDeployed.size === 0 || requestPlan.isPending}
              onClick={() =>
                requestPlan.mutate({
                  operation: 'state-coherence',
                  project: 'CS Level',
                  params: { items: [...toDeployed] },
                })
              }
            >
              Calcular plan
            </Button>
          </div>
        </section>
        <section className="panel" aria-labelledby="jira-manual">
          <h2 id="jira-manual" className="h2">
            Para cambiar a mano en Jira
          </h2>
          {forJira.length === 0 ? (
            <span className="muted">Nada apuntado todavía.</span>
          ) : (
            forJira.map((t) => <Checkbox key={t} label={t} />)
          )}
          <div className="row">
            <Button disabled={forJira.length === 0} onClick={() => void copy()}>
              {copied ? 'Copiada' : 'Copiar lista'}
            </Button>
          </div>
          <span className="caption">
            La consola no escribe en Jira. Al volver a comprobar, lo que ya cuadre sale de la lista.
          </span>
        </section>
      </div>
    </>
  );
}

interface RowProps {
  row: CoherenceRow;
  dictionary: StateDictionary;
  deployed: boolean;
  onToggleDeployed: (id: number) => void;
  onNoteForJira: (text: string) => void;
}

function CoherenceTableRow({
  row,
  dictionary,
  deployed,
  onToggleDeployed,
  onNoteForJira,
}: RowProps) {
  const { pair, comparison: c } = row;
  const adoMeaning = meaningOf(dictionary, 'ado', pair.adoState)?.label ?? 'Sin clasificar';
  const jiraMeaning = meaningOf(dictionary, 'jira', pair.jiraState)?.label ?? 'Sin clasificar';
  const instruction = jiraInstruction(row);
  return (
    <tr data-testid={`coherence-${pair.jiraKey}`}>
      <th scope="row">
        <div className="stack">
          <span>{pair.title}</span>
          <span className="caption">
            {pair.jiraKey} ↔ {pair.adoId}
          </span>
        </div>
      </th>
      <td>
        <div className="stack">
          <span className="strong">{pair.adoState}</span>
          <span className="caption">{adoMeaning}</span>
        </div>
      </td>
      <td>
        <div className="stack">
          <span className="strong">{pair.jiraState}</span>
          <span className="caption">{jiraMeaning}</span>
        </div>
      </td>
      <td>{explain(c)}</td>
      <td>
        <div className="stack" style={{ gap: 8 }}>
          {c.kind === 'jira-ahead' && c.adoTarget !== null && (
            <Checkbox
              checked={deployed}
              onChange={() => onToggleDeployed(pair.adoId)}
              label={`Llevar a ${c.adoTarget}`}
            />
          )}
          {instruction !== null && (
            <Button size="small" onClick={() => onNoteForJira(instruction)}>
              Apuntar para Jira
            </Button>
          )}
          {c.kind === 'unclassified' && <Link to={ROUTES.stateDictionary}>Clasificar estado</Link>}
        </div>
      </td>
    </tr>
  );
}
