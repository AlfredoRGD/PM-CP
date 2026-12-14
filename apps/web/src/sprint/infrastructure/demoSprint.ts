import { clone, delay } from '../../shared/infrastructure/delay';
import type {
  ParentItem,
  ProjectKey,
  ProjectSprints,
  SprintPort,
  TaskProposal,
} from '../application/ports';
import type { PersonCapacity } from '../domain/capacity';
import type { Candidate } from '../domain/compose';

const SPRINTS: ProjectSprints = {
  current: { id: 's25', name: 'Sprint 25 (ejemplo)', workingDays: 10 },
  next: { id: 's26', name: 'Sprint 26 (ejemplo)', workingDays: 10 },
  states: ['New', 'Approved', 'Committed', 'Done', 'Deployed'],
  openStates: ['New', 'Approved', 'Committed'],
};

const PEOPLE: readonly PersonCapacity[] = [
  { person: 'Persona A', daysOff: 0, hoursPerDay: 6, assignedHours: 52 },
  { person: 'Persona B', daysOff: 2, hoursPerDay: 6, assignedHours: 55 },
  { person: 'Persona C', daysOff: 1, hoursPerDay: 6, assignedHours: 30 },
  { person: 'Persona D', daysOff: 0, hoursPerDay: 4, assignedHours: 40 },
];

const CANDIDATES: readonly Candidate[] = [
  {
    id: '5174',
    title: 'Corte de llamadas al transferir',
    type: 'Bug',
    reference: 'J-240 ↔ 5174',
    priority: 'Highest',
    estimateHours: 24,
    internal: false,
  },
  {
    id: '5132',
    title: 'Vista de detalle de PNR para el agente',
    type: 'PBI',
    reference: 'J-214 ↔ 5132',
    priority: 'High',
    estimateHours: 40,
    internal: false,
  },
  {
    id: '5151',
    title: 'El filtro por cola no guarda la selección',
    type: 'Bug',
    reference: 'J-230 ↔ 5151',
    priority: 'High',
    estimateHours: 12,
    internal: false,
  },
  {
    id: '5140',
    title: 'KPI de llamadas atendidas por franja',
    type: 'PBI',
    reference: 'J-221 ↔ 5140',
    priority: 'Medium',
    estimateHours: 32,
    internal: false,
  },
  {
    id: 'J-233',
    title: 'Exportar llamadas a CSV',
    type: 'PBI',
    reference: 'J-233 · aún sin ítem en Azure DevOps',
    priority: 'Medium',
    estimateHours: 28,
    internal: false,
  },
  {
    id: 'J-236',
    title: 'Ajustes de idioma por agente',
    type: 'PBI',
    reference: 'J-236 · aún sin ítem en Azure DevOps',
    priority: 'Low',
    estimateHours: 16,
    internal: false,
  },
  {
    id: '5166',
    title: 'Subir la versión del SDK de telefonía',
    type: 'PBI',
    reference: '5166 · interno, sin Jira',
    priority: null,
    estimateHours: 20,
    internal: true,
  },
];

const PARENTS: readonly ParentItem[] = [
  {
    id: 5132,
    title: 'Vista de detalle de PNR para el agente',
    type: 'PBI',
    jiraKey: 'J-214',
    estimateHours: 40,
    owner: 'Persona A',
    description:
      'El agente necesita ver en una sola pantalla los datos del PNR mientras atiende la llamada.',
    acceptanceCriteria: [
      'La vista carga los datos del PNR al recibir la llamada.',
      'Muestra el historial de contactos anteriores.',
      'Se puede usar solo con teclado.',
    ],
  },
  {
    id: 5140,
    title: 'KPI de llamadas atendidas por franja',
    type: 'PBI',
    jiraKey: 'J-221',
    estimateHours: 32,
    owner: 'Persona C',
    description: 'El supervisor quiere ver cuántas llamadas se atienden en cada franja horaria.',
    acceptanceCriteria: [
      'Muestra las llamadas atendidas por franja de una hora.',
      'Se puede filtrar por cola.',
    ],
  },
];

const TASKS: Record<number, readonly TaskProposal[]> = {
  5132: [
    {
      id: 't1',
      title: 'Maquetar la cabecera y los datos del PNR',
      assignee: 'Persona A',
      similarClosedHours: [5, 6, 8],
    },
    {
      id: 't2',
      title: 'Servicio de consulta del historial de contactos',
      assignee: 'Persona C',
      similarClosedHours: [8, 10, 12],
    },
    {
      id: 't3',
      title: 'Pruebas de la vista',
      assignee: 'Persona B',
      similarClosedHours: [3, 4, 4, 6],
    },
    {
      id: 't4',
      title: 'Navegación solo con teclado',
      assignee: 'Persona A',
      similarClosedHours: [],
    },
  ],
  5140: [
    {
      id: 't5',
      title: 'Consulta agregada por franja',
      assignee: 'Persona C',
      similarClosedHours: [6, 8],
    },
    {
      id: 't6',
      title: 'Gráfico por franja en el panel',
      assignee: 'Persona C',
      similarClosedHours: [5, 7, 9],
    },
    { id: 't7', title: 'Filtro por cola', assignee: 'Persona D', similarClosedHours: [3] },
  ],
};

const OVERLOAD_HOURS = 20;

/** Item counts per type in the current sprint; mid-sprint leaves most work open. */
const SPRINT_ITEMS = {
  usual: [
    { type: 'PBI', open: 6, closed: 9 },
    { type: 'Bug', open: 2, closed: 1 },
    { type: 'Tarea', open: 11, closed: 20 },
  ],
  midSprint: [
    { type: 'PBI', open: 12, closed: 3 },
    { type: 'Bug', open: 3, closed: 0 },
    { type: 'Tarea', open: 24, closed: 7 },
  ],
} as const;

interface DemoSprintOptions {
  /** Every person carries more estimated work than capacity (scenario capacidad-excedida). */
  readonly overloaded?: boolean;
  /** The sprint is half done (scenario sprint-a-medias). */
  readonly midSprint?: boolean;
}

/** Demo data is the same for the four projects; the selected project only changes labels. */
export function createDemoSprint({
  overloaded = false,
  midSprint = false,
}: DemoSprintOptions = {}): SprintPort {
  const people = overloaded
    ? PEOPLE.map((p) => ({ ...p, assignedHours: p.assignedHours + OVERLOAD_HOURS }))
    : PEOPLE;
  const sprintItems = midSprint ? SPRINT_ITEMS.midSprint : SPRINT_ITEMS.usual;
  return {
    sprints: () => delay(clone(SPRINTS)),
    rolloverPreview: ({ carryStates, exceptions }) => {
      const factor = carryStates.length / SPRINTS.openStates.length;
      const move = (n: number) => Math.round(n * factor);
      const rows = sprintItems.map((r, i) => {
        const moved = Math.max(0, move(r.open) - (i === 0 ? exceptions.length : 0));
        return { type: r.type, move: moved, stay: r.open + r.closed - moved };
      });
      return delay({ byType: rows });
    },
    capacity: (_project: ProjectKey, sprintId) =>
      delay({
        sprint: sprintId === SPRINTS.next.id ? SPRINTS.next : SPRINTS.current,
        people: clone(people),
        unestimatedItems: 4,
      }),
    composeInput: () =>
      delay({
        sprint: SPRINTS.next,
        teamCapacityHours: 202,
        committedHours: 62,
        candidates: clone(CANDIDATES),
        orderRule:
          'Orden en CS Level: la prioridad de Jira y, a igual prioridad, su orden en el backlog de Jira. Lo interno va al final hasta que lo coloques. En Operations, I2 y Airlines se usa el orden del backlog de Azure DevOps.',
      }),
    parents: () => delay(clone(PARENTS)),
    proposeTasks: (parentId) => delay(clone(TASKS[parentId] ?? []), 300),
  };
}
