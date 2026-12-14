import { Button, Checkbox, Field, Input, Radio, RadioGroup } from '@fluentui/react-components';
import { useQuery } from '@tanstack/react-query';
import { useState } from 'react';
import { useRequestPlan } from '../../change-plan/published/useRequestPlan';
import { sum } from '../../shared/domain/hours';
import { AsyncView } from '../../shared/ui/AsyncView';
import { PageHeader } from '../../shared/ui/PageHeader';
import type { ProjectKey, ProjectSprints, RolloverParams } from '../application/ports';
import { PROJECT_NAME, ProjectSelect } from './ProjectSelect';
import { useSprintPort } from './ports';

export function GenerateSprintPage() {
  const port = useSprintPort();
  const [project, setProject] = useState<ProjectKey>('cs-level');
  const sprints = useQuery({
    queryKey: ['sprints', project],
    queryFn: () => port.sprints(project),
  });
  return (
    <>
      <PageHeader
        title="Generar sprint"
        description="Crea el sprint siguiente y arrastra lo que no se cerró, o clona un sprint entero. A la derecha ves lo que pasaría antes de calcular el plan."
      />
      <AsyncView query={sprints}>
        {(data) => (
          <GenerateForm key={project} project={project} onProject={setProject} sprints={data} />
        )}
      </AsyncView>
    </>
  );
}

function parseExceptions(text: string): number[] {
  return text
    .split(/[\s,;]+/)
    .map(Number)
    .filter((n) => Number.isInteger(n) && n > 0);
}

interface FormProps {
  project: ProjectKey;
  onProject: (p: ProjectKey) => void;
  sprints: ProjectSprints;
}

function GenerateForm({ project, onProject, sprints }: FormProps) {
  const port = useSprintPort();
  const requestPlan = useRequestPlan();
  const [mode, setMode] = useState<RolloverParams['mode']>('rollover');
  const [carry, setCarry] = useState<readonly string[]>(sprints.openStates);
  const [exceptionsText, setExceptionsText] = useState('');
  const [keepAssignee, setKeepAssignee] = useState(true);
  const [withTasks, setWithTasks] = useState(true);
  const params: RolloverParams = {
    project,
    mode,
    sourceSprintId: sprints.current.id,
    carryStates: carry,
    exceptions: parseExceptions(exceptionsText),
  };
  const preview = useQuery({
    queryKey: ['rollover-preview', params],
    queryFn: () => port.rolloverPreview(params),
  });
  const toggle = (state: string) =>
    setCarry(carry.includes(state) ? carry.filter((s) => s !== state) : [...carry, state]);

  return (
    <div className="split">
      <form
        className="card"
        style={{ gap: 16 }}
        onSubmit={(e) => e.preventDefault()}
        aria-label="Parámetros del sprint"
      >
        <ProjectSelect value={project} onChange={onProject} />
        <Field label="Qué hacer">
          <RadioGroup value={mode} onChange={(_, d) => setMode(d.value as RolloverParams['mode'])}>
            <Radio value="rollover" label="Crear el siguiente y arrastrar lo no cerrado" />
            <Radio value="clone" label="Clonar un sprint entero en otro" />
          </RadioGroup>
        </Field>
        <div className="grid" style={{ gridTemplateColumns: '1fr 1fr' }}>
          <Field label="Sprint de origen">
            <Input readOnly value={sprints.current.name} />
          </Field>
          <Field label="Nombre del nuevo">
            <Input defaultValue={sprints.next.name} />
          </Field>
        </div>
        {/* A group, not a Field: Field gives its one control id to every checkbox inside it. */}
        <div
          role="group"
          aria-labelledby="carry-states"
          aria-describedby="carry-states-hint"
          className="stack"
          style={{ gap: 4 }}
        >
          <span id="carry-states" className="strong">
            Se arrastran los ítems en estado
          </span>
          <div className="row">
            {sprints.states.map((s) => (
              <Checkbox key={s} label={s} checked={carry.includes(s)} onChange={() => toggle(s)} />
            ))}
          </div>
          <span id="carry-states-hint" className="caption">
            Estados leídos del proyecto elegido
          </span>
        </div>
        <Checkbox
          label="Conservar a quién está asignado cada ítem"
          checked={keepAssignee}
          onChange={(_, d) => setKeepAssignee(d.checked === true)}
        />
        <Checkbox
          label="Arrastrar también las tareas hijas abiertas"
          checked={withTasks}
          onChange={(_, d) => setWithTasks(d.checked === true)}
        />
        <Field label="Excepciones" hint="Números de ítem que no se mueven, separados por comas">
          <Input
            value={exceptionsText}
            onChange={(_, d) => setExceptionsText(d.value)}
            placeholder="Números de ítem"
          />
        </Field>
        <div className="row">
          <Button
            appearance="primary"
            disabled={carry.length === 0 || requestPlan.isPending}
            onClick={() =>
              requestPlan.mutate({
                operation: mode === 'rollover' ? 'sprint-rollover' : 'sprint-clone',
                project: PROJECT_NAME[project],
                params: { ...params, keepAssignee, withTasks },
              })
            }
          >
            Calcular plan
          </Button>
          <Button
            onClick={() => {
              setCarry(sprints.openStates);
              setExceptionsText('');
            }}
          >
            Limpiar
          </Button>
        </div>
      </form>
      <section className="panel" aria-labelledby="preview">
        <h2 id="preview" className="h2">
          Lo que pasaría
        </h2>
        <ul className="stack" style={{ margin: 0, paddingLeft: 20, gap: 6 }}>
          <li>
            Se crea la iteración {sprints.next.name} en {PROJECT_NAME[project]}, con sus fechas.
          </li>
          <li>
            Los ítems abiertos de {sprints.current.name} cambian de iteración. Lo demás no se toca.
          </li>
          <li>Los cerrados se quedan donde están.</li>
        </ul>
        <AsyncView query={preview}>
          {(p) => (
            <div className="table-wrap">
              <table className="table" style={{ minWidth: 0 }} aria-label="Vista previa">
                <thead>
                  <tr>
                    <th scope="col">Tipo</th>
                    <th scope="col" className="num">
                      Se mueven
                    </th>
                    <th scope="col" className="num">
                      Se quedan
                    </th>
                  </tr>
                </thead>
                <tbody>
                  {p.byType.map((r) => (
                    <tr key={r.type}>
                      <th scope="row">{r.type}</th>
                      <td className="num">{r.move}</td>
                      <td className="num">{r.stay}</td>
                    </tr>
                  ))}
                </tbody>
                <tfoot>
                  <tr>
                    <th scope="row">Total</th>
                    <td className="num">{sum(p.byType.map((r) => r.move))}</td>
                    <td className="num">{sum(p.byType.map((r) => r.stay))}</td>
                  </tr>
                </tfoot>
              </table>
            </div>
          )}
        </AsyncView>
        {project === 'cs-level' && (
          <span className="caption">
            En CS Level el sprint de Jira no se toca. Al terminar se te da la lista de ítems
            enlazados que han cambiado de sprint, para moverlos allí a mano.
          </span>
        )}
      </section>
    </div>
  );
}
