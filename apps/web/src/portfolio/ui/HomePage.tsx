import { Button } from '@fluentui/react-components';
import { useQuery } from '@tanstack/react-query';
import { Link } from 'react-router';
import { ConnectionsSummary } from '../../access/published/ConnectionsSummary';
import { AsyncView } from '../../shared/ui/AsyncView';
import { PageHeader } from '../../shared/ui/PageHeader';
import { ROUTES, type RoutePath } from '../../shared/ui/routes';
import { StatusChip } from '../../shared/ui/StatusChip';
import { formatHours } from '../../shared/domain/hours';
import { loadOf, type ProjectSummary } from '../domain/project';
import { usePortfolioPort } from './ports';

interface Operation {
  scope: string;
  title: string;
  text: string;
  cta: string;
  to: RoutePath;
  csOnly: boolean;
}

const OPERATIONS: readonly Operation[] = [
  {
    scope: 'Solo CS Level',
    csOnly: true,
    title: 'Igualar ítems con Jira',
    cta: 'Revisar parejas',
    to: ROUTES.matching,
    text: 'Propone parejas entre Rambla y CS Level por título y contexto. Tú confirmas cada una y el enlace queda guardado.',
  },
  {
    scope: 'Solo CS Level',
    csOnly: true,
    title: 'Coherencia de estados',
    cta: 'Ver diferencias',
    to: ROUTES.stateCoherence,
    text: 'Compara el estado de cada pareja enlazada. Corrige el lado de Azure DevOps y lista lo que toca cambiar a mano en Jira.',
  },
  {
    scope: 'Los cuatro proyectos',
    csOnly: false,
    title: 'Generar sprint',
    cta: 'Preparar sprint',
    to: ROUTES.sprintGenerate,
    text: 'Crea el sprint siguiente y arrastra lo que no se cerró, o clona un sprint entero. Conserva a quién está asignado cada ítem.',
  },
  {
    scope: 'Los cuatro proyectos',
    csOnly: false,
    title: 'Capacidad del equipo',
    cta: 'Ver capacidad',
    to: ROUTES.capacity,
    text: 'Días libres y horas por persona en el sprint, frente a las horas estimadas que ya tiene asignadas.',
  },
  {
    scope: 'Los cuatro proyectos',
    csOnly: false,
    title: 'Conformar el sprint',
    cta: 'Montar sprint',
    to: ROUTES.sprintCompose,
    text: 'Ordena el trabajo candidato y lo encaja contra la capacidad. En CS Level manda la prioridad que marca Jira.',
  },
  {
    scope: 'Los cuatro proyectos',
    csOnly: false,
    title: 'Crear ítems y tareas',
    cta: 'Proponer tareas',
    to: ROUTES.newTasks,
    text: 'Genera tareas hijas desde el texto del PBI o del bug, con una estimación apoyada en ítems parecidos ya cerrados.',
  },
  {
    scope: 'Los cuatro proyectos',
    csOnly: false,
    title: 'Delivery y aviso',
    cta: 'Revisar delivery',
    to: ROUTES.delivery,
    text: 'Qué cuelga de una delivery, qué le falta, y el borrador del correo para avisar de lo que entra.',
  },
];

const APPLY_STEPS = [
  ['1 · Plan', 'La operación calcula qué cambiaría. No envía nada.'],
  ['2 · Revisión', 'Ves ítem por ítem el valor de antes y el de después.'],
  ['3 · Aplicar', 'Se pide el permiso de escritura, se prueba con un ítem y luego va el resto.'],
  ['4 · Registro', 'Queda anotado cada valor anterior para poder deshacer.'],
] as const;

export function HomePage() {
  const port = usePortfolioPort();
  const projects = useQuery({ queryKey: ['projects'], queryFn: () => port.listProjects() });
  return (
    <>
      <PageHeader
        title="Tus cuatro proyectos"
        description="Datos en vivo de cada sistema. No hay copia local."
        aside={<ConnectionsSummary />}
      />
      <AsyncView
        query={projects}
        isEmpty={(d) => d.length === 0}
        emptyText="No hay proyectos dados de alta."
      >
        {(list) => <ProjectsTable projects={list} />}
      </AsyncView>
      <section className="section" aria-labelledby="ops">
        <h2 id="ops">Operaciones</h2>
        <div className="grid">
          {OPERATIONS.map((op) => (
            <article key={op.title} className="card">
              <span
                className="caption strong"
                style={{ color: op.csOnly ? 'var(--color-brand-bg4)' : undefined }}
              >
                {op.scope}
              </span>
              <h3>{op.title}</h3>
              <p style={{ margin: 0, flexGrow: 1, color: 'var(--color-fg1)' }}>{op.text}</p>
              <div>
                <Link to={op.to}>
                  <Button>{op.cta}</Button>
                </Link>
              </div>
            </article>
          ))}
        </div>
      </section>
      <section className="section" aria-labelledby="rules">
        <h2 id="rules">Reglas de equivalencia con Jira</h2>
        <div className="grid">
          <Link
            to={ROUTES.stateDictionary}
            className="card"
            style={{ textDecoration: 'none', color: 'inherit' }}
          >
            <h3>Diccionario de estados</h3>
            <span>
              A qué equivale cada estado de un lado en el otro, y qué significa «hecho» en cada uno.
            </span>
          </Link>
          <Link
            to={ROUTES.fieldMap}
            className="card"
            style={{ textDecoration: 'none', color: 'inherit' }}
          >
            <h3>Homologación de campos</h3>
            <span>
              Qué campo de una plantilla corresponde a cuál de la otra, y cómo se convierte el
              valor.
            </span>
          </Link>
        </div>
      </section>
      <section className="panel" aria-labelledby="how">
        <h2 id="how" className="h2">
          Así se aplica cualquier cambio
        </h2>
        <ol className="grid" style={{ listStyle: 'none', margin: 0, padding: 0 }}>
          {APPLY_STEPS.map(([title, text]) => (
            <li key={title} className="stack">
              <span className="strong">{title}</span>
              <span>{text}</span>
            </li>
          ))}
        </ol>
      </section>
    </>
  );
}

const LOAD_VIEW = {
  free: { tone: 'success', label: 'Con margen' },
  exact: { tone: 'info', label: 'Justo' },
  over: { tone: 'danger', label: 'Excedido' },
} as const;

function ProjectsTable({ projects }: { projects: readonly ProjectSummary[] }) {
  return (
    <div className="table-wrap">
      <table className="table" aria-label="Proyectos">
        <thead>
          <tr>
            {[
              'Proyecto',
              'Azure DevOps',
              'Sprint en curso',
              'Capacidad frente a lo estimado',
              'Jira',
            ].map((h) => (
              <th key={h} scope="col">
                {h}
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {projects.map((p) => {
            const load = LOAD_VIEW[loadOf(p)];
            return (
              <tr key={p.id}>
                <th scope="row">
                  <div className="stack">
                    <span className="strong">{p.name}</span>
                    <span className="caption">{p.description}</span>
                  </div>
                </th>
                <td>{p.organization}</td>
                <td>{p.currentSprint}</td>
                <td>
                  <div className="stack">
                    <span>
                      {formatHours(p.capacityHours)} / {formatHours(p.estimatedHours)} estimadas
                    </span>
                    <StatusChip tone={load.tone} label={load.label} />
                  </div>
                </td>
                <td>
                  {p.jira === null ? (
                    <span className="muted">No tiene</span>
                  ) : (
                    <div className="stack">
                      <span>{p.jira.name}</span>
                      <span className="caption">{p.jira.unpairedItems} ítems sin pareja</span>
                    </div>
                  )}
                </td>
              </tr>
            );
          })}
        </tbody>
      </table>
    </div>
  );
}
