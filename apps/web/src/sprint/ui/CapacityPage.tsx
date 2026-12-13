import { Button, Field, Select, Tab, TabList } from '@fluentui/react-components';
import { useQuery } from '@tanstack/react-query';
import { useState } from 'react';
import { Link } from 'react-router';
import { useRequestPlan } from '../../change-plan/published/useRequestPlan';
import { formatHours } from '../../shared/domain/hours';
import { AsyncView } from '../../shared/ui/AsyncView';
import { PageHeader } from '../../shared/ui/PageHeader';
import { ROUTES } from '../../shared/ui/routes';
import { StatusChip } from '../../shared/ui/StatusChip';
import type { ProjectKey, TeamCapacity } from '../application/ports';
import { balanceLabel, capacityLines, teamTotals } from '../domain/capacity';
import { PROJECT_NAME } from './ProjectSelect';
import { useSprintPort } from './ports';

export function CapacityPage() {
  const port = useSprintPort();
  const [project, setProject] = useState<ProjectKey>('cs-level');
  const [sprintId, setSprintId] = useState('s25');
  const sprints = useQuery({
    queryKey: ['sprints', project],
    queryFn: () => port.sprints(project),
  });
  const capacity = useQuery({
    queryKey: ['capacity', project, sprintId],
    queryFn: () => port.capacity(project, sprintId),
  });
  return (
    <>
      <PageHeader
        title="Capacidad del equipo"
        description="Horas que tiene cada persona en el sprint frente a las horas estimadas que ya tiene asignadas."
      />
      <TabList selectedValue={project} onTabSelect={(_, d) => setProject(d.value as ProjectKey)}>
        {(Object.keys(PROJECT_NAME) as ProjectKey[]).map((p) => (
          <Tab key={p} value={p}>
            {PROJECT_NAME[p]}
          </Tab>
        ))}
      </TabList>
      <div className="row">
        <Field label="Sprint">
          <Select value={sprintId} onChange={(_, d) => setSprintId(d.value)}>
            {sprints.data &&
              [sprints.data.current, sprints.data.next].map((s) => (
                <option key={s.id} value={s.id}>
                  {s.name} · {s.workingDays} días laborables
                </option>
              ))}
          </Select>
        </Field>
      </div>
      <AsyncView
        query={capacity}
        isEmpty={(c) => c.people.length === 0}
        emptyText="Este sprint no tiene capacidad configurada en Azure DevOps."
      >
        {(data) => <CapacityTable project={project} data={data} />}
      </AsyncView>
    </>
  );
}

function CapacityTable({ project, data }: { project: ProjectKey; data: TeamCapacity }) {
  const requestPlan = useRequestPlan();
  const lines = capacityLines(data.people, data.sprint.workingDays);
  const totals = teamTotals(lines);
  const tone = (h: number) => (h < 0 ? 'danger' : h === 0 ? 'info' : 'success');
  return (
    <>
      <div className="table-wrap">
        <table className="table" aria-label="Capacidad por persona">
          <thead>
            <tr>
              {[
                'Persona',
                'Días libres',
                'Horas al día',
                'Capacidad',
                'Estimado asignado',
                'Balance',
              ].map((h, i) => (
                <th key={h} scope="col" className={i > 0 && i < 5 ? 'num' : undefined}>
                  {h}
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            {lines.map((l) => (
              <tr key={l.person}>
                <th scope="row">{l.person}</th>
                <td className="num">{l.daysOff}</td>
                <td className="num">{l.hoursPerDay}</td>
                <td className="num">{formatHours(l.capacityHours)}</td>
                <td className="num">{formatHours(l.assignedHours)}</td>
                <td>
                  <StatusChip tone={tone(l.balanceHours)} label={balanceLabel(l.balanceHours)} />
                </td>
              </tr>
            ))}
          </tbody>
          <tfoot>
            <tr>
              <th scope="row">Equipo</th>
              <td className="num">{totals.daysOff}</td>
              <td />
              <td className="num">{formatHours(totals.capacityHours)}</td>
              <td className="num">{formatHours(totals.assignedHours)}</td>
              <td>
                <StatusChip
                  tone={tone(totals.balanceHours)}
                  label={balanceLabel(totals.balanceHours)}
                />
              </td>
            </tr>
          </tfoot>
        </table>
      </div>
      <div className="split">
        {data.unestimatedItems > 0 ? (
          <div className="notice" data-tone="warning">
            <span className="strong">Trabajo sin estimar.</span> {data.unestimatedItems} ítems del
            sprint no tienen horas. No entran en este cálculo, así que el balance real es peor de lo
            que se ve. <Link to={ROUTES.newTasks}>Estimar ahora</Link>
          </div>
        ) : (
          <span />
        )}
        <section className="panel" aria-labelledby="sources">
          <h2 id="sources" className="h2">
            De dónde sale cada número
          </h2>
          <span>
            Los días libres y las horas al día se leen de la capacidad del equipo en Azure DevOps.
            Lo asignado es la suma del trabajo restante de las tareas de cada persona.
          </span>
          <span className="caption">
            Cambiar días libres escribe en Azure DevOps y pasa por un plan.
          </span>
          <div>
            <Button
              onClick={() =>
                requestPlan.mutate({
                  operation: 'capacity',
                  project: PROJECT_NAME[project],
                  params: { sprintId: data.sprint.id },
                })
              }
            >
              Editar días libres
            </Button>
          </div>
        </section>
      </div>
    </>
  );
}
