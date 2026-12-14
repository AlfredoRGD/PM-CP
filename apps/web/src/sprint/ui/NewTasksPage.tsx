import { Button, Field, Input, Select } from '@fluentui/react-components';
import { useQuery } from '@tanstack/react-query';
import { useState } from 'react';
import { useRequestPlan } from '../../change-plan/published/useRequestPlan';
import { formatHours, sum } from '../../shared/domain/hours';
import { AsyncView } from '../../shared/ui/AsyncView';
import { PageHeader } from '../../shared/ui/PageHeader';
import { StatusChip } from '../../shared/ui/StatusChip';
import type { ParentItem, TaskProposal } from '../application/ports';
import { estimateFrom } from '../domain/estimate';
import { useSprintPort } from './ports';

export function NewTasksPage() {
  const port = useSprintPort();
  const parents = useQuery({
    queryKey: ['parents', 'cs-level'],
    queryFn: () => port.parents('cs-level'),
  });
  return (
    <>
      <PageHeader
        title="Nuevos ítems y tareas"
        description="A partir del texto de un PBI o de un bug se proponen sus tareas, con horas apoyadas en trabajo parecido ya cerrado. Tú corriges y decides qué se crea."
      />
      <AsyncView
        query={parents}
        isEmpty={(d) => d.length === 0}
        emptyText="No hay PBI ni bugs abiertos para proponer tareas."
      >
        {(list) => list[0] !== undefined && <ParentPicker parents={list} initial={list[0]} />}
      </AsyncView>
    </>
  );
}

function ParentPicker({
  parents,
  initial,
}: {
  parents: readonly ParentItem[];
  initial: ParentItem;
}) {
  const [parentId, setParentId] = useState(initial.id);
  const parent = parents.find((p) => p.id === parentId) ?? initial;
  return (
    <div className="split" style={{ gridTemplateColumns: 'minmax(280px, 2fr) minmax(0, 3fr)' }}>
      <section className="card" aria-label="Ítem padre">
        <Field label="Ítem padre">
          <Select value={String(parentId)} onChange={(_, d) => setParentId(Number(d.value))}>
            {parents.map((p) => (
              <option key={p.id} value={p.id}>
                {p.id} · {p.title}
              </option>
            ))}
          </Select>
        </Field>
        <span className="caption">
          {parent.type} · CS Level{parent.jiraKey !== null && ` · enlazado con ${parent.jiraKey}`} ·
          estimado en {formatHours(parent.estimateHours)}
        </span>
        <span className="strong">Descripción</span>
        <span>{parent.description}</span>
        <span className="strong">Criterios de aceptación</span>
        <ul style={{ margin: 0, paddingLeft: 20 }}>
          {parent.acceptanceCriteria.map((c) => (
            <li key={c}>{c}</li>
          ))}
        </ul>
      </section>
      <ProposedTasks key={parent.id} parent={parent} />
    </div>
  );
}

interface EditableTask {
  id: string;
  title: string;
  assignee: string;
  hours: number | null;
  references: readonly number[];
  supported: boolean;
}

function toEditable(t: TaskProposal): EditableTask {
  const estimate = estimateFrom(t.similarClosedHours);
  return {
    id: t.id,
    title: t.title,
    assignee: t.assignee,
    hours: estimate.hours,
    references: estimate.references,
    supported: estimate.supported,
  };
}

function ProposedTasks({ parent }: { parent: ParentItem }) {
  const port = useSprintPort();
  const requestPlan = useRequestPlan();
  const proposals = useQuery({
    queryKey: ['tasks', parent.id],
    queryFn: () => port.proposeTasks(parent.id),
  });
  const [edits, setEdits] = useState<ReadonlyMap<string, number>>(new Map());
  return (
    <section className="section" aria-labelledby="proposed">
      <div className="row" style={{ justifyContent: 'space-between' }}>
        <h2 id="proposed">Tareas propuestas</h2>
        <Button
          onClick={() => {
            setEdits(new Map());
            void proposals.refetch();
          }}
        >
          Volver a proponer
        </Button>
      </div>
      <AsyncView
        query={proposals}
        isEmpty={(d) => d.length === 0}
        emptyText="No hay propuesta para este ítem."
      >
        {(list) => {
          const tasks = list
            .map(toEditable)
            .map((t) => ({ ...t, hours: edits.get(t.id) ?? t.hours }));
          const total = sum(tasks.map((t) => t.hours ?? 0));
          return (
            <>
              <div className="table-wrap">
                <table className="table" aria-label="Tareas propuestas">
                  <thead>
                    <tr>
                      {['Tarea', 'Para', 'Horas', 'En qué se apoya'].map((h) => (
                        <th key={h} scope="col">
                          {h}
                        </th>
                      ))}
                    </tr>
                  </thead>
                  <tbody>
                    {tasks.map((t) => (
                      <tr key={t.id} data-testid={`task-${t.id}`}>
                        <th scope="row">{t.title}</th>
                        <td>{t.assignee}</td>
                        <td style={{ width: 96 }}>
                          <Input
                            type="number"
                            aria-label={`Horas de ${t.title}`}
                            value={t.hours === null ? '' : String(t.hours)}
                            onChange={(_, d) => setEdits(new Map(edits).set(t.id, Number(d.value)))}
                            contentAfter="h"
                          />
                        </td>
                        <td>
                          {t.supported ? (
                            <span className="caption">
                              {t.references.length} tareas parecidas ya cerradas:{' '}
                              {t.references.join(', ')} h.
                            </span>
                          ) : (
                            <div className="stack">
                              <StatusChip tone="warning" label="Sin apoyo" />
                              <span className="caption">
                                No hay tareas parecidas cerradas suficientes. Revisa esta cifra.
                              </span>
                            </div>
                          )}
                        </td>
                      </tr>
                    ))}
                  </tbody>
                  <tfoot>
                    <tr>
                      <th scope="row">Total</th>
                      <td />
                      <td>{formatHours(total)}</td>
                      <td className="caption">
                        {parent.estimateHours - total >= 0
                          ? `Quedan ${parent.estimateHours - total} h del ítem sin repartir`
                          : `Se pasa en ${total - parent.estimateHours} h de la estimación del ítem`}
                      </td>
                    </tr>
                  </tfoot>
                </table>
              </div>
              <span className="caption">
                Las horas son la mediana de tareas parecidas ya cerradas en el mismo proyecto. Cada
                tarea se asigna a quien lleva el padre, salvo que lo cambies. No se crea nada hasta
                que apliques el plan.
              </span>
              <div>
                <Button
                  appearance="primary"
                  disabled={requestPlan.isPending}
                  onClick={() =>
                    requestPlan.mutate({
                      operation: 'child-from-context',
                      project: 'CS Level',
                      params: { parentId: parent.id, tasks: tasks.length },
                    })
                  }
                >
                  Calcular plan
                </Button>
              </div>
            </>
          );
        }}
      </AsyncView>
    </section>
  );
}
