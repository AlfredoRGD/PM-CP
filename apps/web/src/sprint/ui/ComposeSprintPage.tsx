import { Button, Checkbox } from '@fluentui/react-components';
import { useQuery } from '@tanstack/react-query';
import { useState } from 'react';
import { Link } from 'react-router';
import { useRequestPlan } from '../../change-plan/published/useRequestPlan';
import { formatHours } from '../../shared/domain/hours';
import { AsyncView } from '../../shared/ui/AsyncView';
import { PageHeader } from '../../shared/ui/PageHeader';
import { ROUTES } from '../../shared/ui/routes';
import { StatusChip } from '../../shared/ui/StatusChip';
import type { ComposeInput } from '../application/ports';
import { compose, type Fit } from '../domain/compose';
import { useSprintPort } from './ports';

const FIT_LABEL: Record<Fit, string> = {
  in: 'Entra',
  'no-fit': 'No cabe',
  decide: 'Decide tú',
  out: 'Fuera',
};

export function ComposeSprintPage() {
  const port = useSprintPort();
  const input = useQuery({
    queryKey: ['compose-input', 'cs-level'],
    queryFn: () => port.composeInput('cs-level'),
  });
  return (
    <>
      <PageHeader
        title="Conformar el sprint"
        description={`El trabajo candidato de CS Level${input.data ? ` para ${input.data.sprint.name}` : ''}, en orden, y hasta dónde llega la capacidad. Puedes meter o sacar un ítem a mano; el acumulado se recalcula.`}
      />
      <AsyncView
        query={input}
        isEmpty={(d) => d.candidates.length === 0}
        emptyText="No hay trabajo candidato para el próximo sprint."
      >
        {(data) => <Compose input={data} />}
      </AsyncView>
    </>
  );
}

function Compose({ input }: { input: ComposeInput }) {
  const [overrides, setOverrides] = useState<ReadonlyMap<string, boolean>>(new Map());
  const requestPlan = useRequestPlan();
  const freeHours = input.teamCapacityHours - input.committedHours;
  const result = compose(input.candidates, freeHours, overrides);
  const toggle = (id: string, selected: boolean) =>
    setOverrides(new Map(overrides).set(id, selected));
  const selected = result.rows.filter((r) => r.selected);

  return (
    <div className="split">
      <div className="stack" style={{ gap: 12 }}>
        <div className="table-wrap">
          <table className="table" aria-label="Trabajo candidato">
            <thead>
              <tr>
                {[
                  'Orden',
                  'Ítem',
                  'Prioridad en Jira',
                  'Estimación',
                  'Acumulado',
                  'En el sprint',
                ].map((h) => (
                  <th key={h} scope="col">
                    {h}
                  </th>
                ))}
              </tr>
            </thead>
            <tbody>
              {result.rows.map((r) => (
                <tr key={r.candidate.id} data-testid={`candidate-${r.candidate.id}`}>
                  <td className="num">{r.order}</td>
                  <th scope="row">
                    <div className="stack">
                      <span>{r.candidate.title}</span>
                      <span className="caption">
                        {r.candidate.type} · {r.candidate.reference}
                      </span>
                    </div>
                  </th>
                  <td>{r.candidate.priority ?? <span className="muted">No tiene</span>}</td>
                  <td className="num">{formatHours(r.candidate.estimateHours)}</td>
                  <td className="num">{formatHours(r.cumulativeHours)}</td>
                  <td>
                    <Checkbox
                      checked={r.selected}
                      onChange={(_, d) => toggle(r.candidate.id, d.checked === true)}
                      label={FIT_LABEL[r.fit]}
                    />
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
        <span className="caption">{input.orderRule}</span>
      </div>
      <section className="panel" aria-labelledby="capacity-summary">
        <h2 id="capacity-summary" className="h2">
          Capacidad del sprint
        </h2>
        <dl className="kv" style={{ margin: 0 }}>
          <dt>Capacidad del equipo</dt>
          <dd>{formatHours(input.teamCapacityHours)}</dd>
          <dt>Ya comprometido, arrastrado</dt>
          <dd>{formatHours(input.committedHours)}</dd>
          <dt>Libre para trabajo nuevo</dt>
          <dd>{formatHours(freeHours)}</dd>
          <dt>Seleccionado</dt>
          <dd>{formatHours(result.selectedHours)}</dd>
          <dt className="strong">Margen</dt>
          <dd className="strong" data-testid="margin">
            {formatHours(result.marginHours)}
          </dd>
        </dl>
        {result.marginHours < 0 && <StatusChip tone="danger" label="Lo seleccionado no cabe" />}
        <span className="caption">
          El margen es del equipo entero. Que quepa en total no quiere decir que quepa por persona:
          míralo en <Link to={ROUTES.capacity}>capacidad</Link>.
        </span>
        <div>
          <Button
            appearance="primary"
            disabled={selected.length === 0 || requestPlan.isPending}
            onClick={() =>
              requestPlan.mutate({
                operation: 'sprint-compose',
                project: 'CS Level',
                params: { items: selected.length },
              })
            }
          >
            Calcular plan
          </Button>
        </div>
      </section>
    </div>
  );
}
