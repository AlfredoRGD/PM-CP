import { clone, delay } from '../../shared/infrastructure/delay';
import type { CoherenceScope, JiraLinkPort, LinkedPairStates } from '../application/ports';
import type { PairKind, StateDictionary } from '../domain/dictionary';
import type { FieldMap } from '../domain/fieldMap';
import type { MatchingOverview } from '../domain/pairs';

const MATCHING: MatchingOverview = {
  proposals: [
    {
      jira: {
        key: 'J-214',
        type: 'Historia',
        state: 'In Progress',
        priority: 'High',
        title: 'Vista de detalle de PNR para el agente',
      },
      ado: {
        id: 5132,
        type: 'PBI',
        state: 'Committed',
        priority: 3,
        title: 'Detalle PNR: nueva vista de agente',
      },
      confidence: 'high',
      rationale:
        'Título muy parecido y mismo sprint. Al confirmar, la prioridad pasa de 3 a 2: manda Jira.',
      otherCandidates: 0,
    },
    {
      jira: {
        key: 'J-221',
        type: 'Historia',
        state: 'In Progress',
        priority: 'Medium',
        title: 'KPI de llamadas atendidas por franja',
      },
      ado: {
        id: 5140,
        type: 'PBI',
        state: 'Done',
        priority: 3,
        title: 'KPI llamadas atendidas por franja horaria',
      },
      confidence: 'high',
      rationale:
        'Título casi igual. Los estados no cuadran según el diccionario: se verá en coherencia de estados.',
      otherCandidates: 0,
    },
    {
      jira: {
        key: 'J-230',
        type: 'Bug',
        state: 'To Do',
        priority: 'High',
        title: 'El filtro por cola no guarda la selección',
      },
      ado: {
        id: 5151,
        type: 'Bug',
        state: 'New',
        priority: 2,
        title: 'Panel: se pierde el filtro al recargar',
      },
      confidence: 'medium',
      rationale: 'Títulos distintos; coinciden el tipo, la descripción y las fechas.',
      otherCandidates: 2,
    },
  ],
  onlyInJira: [
    {
      key: 'J-233',
      type: 'Historia',
      state: 'To Do',
      priority: 'Medium',
      title: 'Exportar llamadas a CSV',
    },
    {
      key: 'J-236',
      type: 'Historia',
      state: 'To Do',
      priority: 'Low',
      title: 'Ajustes de idioma por agente',
    },
  ],
  onlyInAdo: [
    {
      id: 5166,
      type: 'PBI',
      state: 'Committed',
      priority: null,
      title: 'Subir la versión del SDK de telefonía',
    },
    {
      id: 5170,
      type: 'Bug',
      state: 'New',
      priority: null,
      title: 'Error al cerrar sesión con llamada activa',
    },
  ],
};

const LINKED: readonly (LinkedPairStates & { inCurrentSprint: boolean })[] = [
  {
    title: 'KPI de llamadas atendidas por franja',
    jiraKey: 'J-221',
    adoId: 5140,
    adoState: 'Done',
    jiraState: 'In Progress',
    inCurrentSprint: true,
  },
  {
    title: 'Histórico de llamadas del agente',
    jiraKey: 'J-198',
    adoId: 5101,
    adoState: 'Committed',
    jiraState: 'Done',
    inCurrentSprint: true,
  },
  {
    title: 'Aviso de cola saturada',
    jiraKey: 'J-205',
    adoId: 5117,
    adoState: 'Deployed',
    jiraState: 'In Review',
    inCurrentSprint: true,
  },
  {
    title: 'Ajuste de permisos de supervisor',
    jiraKey: 'J-209',
    adoId: 5123,
    adoState: 'Done',
    jiraState: 'Blocked',
    inCurrentSprint: true,
  },
  {
    title: 'Vista de detalle de PNR para el agente',
    jiraKey: 'J-214',
    adoId: 5132,
    adoState: 'Committed',
    jiraState: 'In Progress',
    inCurrentSprint: true,
  },
  {
    title: 'Grabación de llamadas salientes',
    jiraKey: 'J-150',
    adoId: 5050,
    adoState: 'Deployed',
    jiraState: 'Done',
    inCurrentSprint: false,
  },
];

const PBI_STORY: StateDictionary = {
  pairKind: 'pbi-story',
  meanings: [
    {
      id: 'pending',
      label: 'Pendiente',
      ado: ['New', 'Approved'],
      jira: ['To Do'],
      doneFor: 'none',
      description:
        'Registrado y sin empezar. Azure DevOps lo parte en dos pasos; Jira lo deja en uno.',
    },
    {
      id: 'doing',
      label: 'En curso',
      ado: ['Committed'],
      jira: ['In Progress'],
      doneFor: 'none',
      description: 'Comprometido en el sprint y con alguien trabajando en ello.',
    },
    {
      id: 'review',
      label: 'En validación',
      ado: ['Done'],
      jira: ['In Review'],
      doneFor: 'team',
      description: 'Desarrollo terminado y probado en SBX. El cliente todavía no lo da por bueno.',
    },
    {
      id: 'delivered',
      label: 'Entregado',
      ado: ['Deployed'],
      jira: ['Done'],
      doneFor: 'both',
      description:
        'En producción y aceptado. Es el único punto en que los dos lados dicen «hecho».',
    },
    {
      id: 'withdrawn',
      label: 'Descartado',
      ado: ['Removed'],
      jira: [],
      doneFor: 'not-applicable',
      terminalWithdrawn: true,
      description: 'Se retira del trabajo. En el flujo de Jira no hay un estado propio para esto.',
    },
  ],
  unclassified: [{ side: 'jira', state: 'Blocked', usedByLinkedItems: 1 }],
};

const DICTIONARIES: Record<PairKind, StateDictionary> = {
  'pbi-story': PBI_STORY,
  'bug-bug': {
    pairKind: 'bug-bug',
    meanings: PBI_STORY.meanings.map((m) => (m.id === 'doing' ? { ...m, ado: ['Committed'] } : m)),
    unclassified: [],
  },
  'task-subtask': {
    pairKind: 'task-subtask',
    meanings: [
      {
        id: 'pending',
        label: 'Pendiente',
        ado: ['To Do'],
        jira: ['To Do'],
        doneFor: 'none',
        description: 'Sin empezar.',
      },
      {
        id: 'doing',
        label: 'En curso',
        ado: ['In Progress'],
        jira: ['In Progress'],
        doneFor: 'none',
        description: 'En marcha.',
      },
      {
        id: 'done',
        label: 'Hecha',
        ado: ['Done'],
        jira: ['Done'],
        doneFor: 'both',
        description: 'Terminada.',
      },
    ],
    unclassified: [],
  },
};

const FIELD_MAP: FieldMap = {
  fields: [
    {
      concept: 'Título',
      ado: 'System.Title',
      jira: 'summary',
      conversion: 'Texto tal cual.',
      situation: 'same',
    },
    {
      concept: 'Descripción',
      ado: 'System.Description',
      jira: 'description',
      situation: 'converted',
      conversion:
        'Cada lado guarda el texto en un formato distinto. Se compara el texto, no el estilo.',
    },
    {
      concept: 'Tipo',
      ado: 'System.WorkItemType',
      jira: 'issuetype',
      conversion: 'Tabla de tipos, más abajo.',
      situation: 'table',
    },
    {
      concept: 'Estado',
      ado: 'System.State',
      jira: 'status',
      conversion: 'Por el diccionario de estados.',
      situation: 'table',
    },
    {
      concept: 'Prioridad',
      ado: 'Microsoft.VSTS.Common.Priority',
      adoNote: 'Número de 1 a 4',
      jira: 'priority',
      jiraNote: 'Cinco niveles con nombre',
      conversion: 'Tabla de prioridad, más abajo. Manda Jira: Azure DevOps se ajusta.',
      situation: 'table',
    },
    {
      concept: 'Estimación',
      ado: 'Effort',
      adoNote: 'En PBI. En tareas, Remaining Work en horas',
      jira: 'Story Points',
      jiraNote: 'Campo personalizado',
      conversion:
        'Unidades distintas. No se convierte: se muestran las dos y se avisa si una falta.',
      situation: 'divergent',
    },
    {
      concept: 'Sprint',
      ado: 'System.IterationPath',
      jira: 'Sprint',
      conversion: 'Por nombre y fechas del sprint. Si no cuadran, se avisa.',
      situation: 'table',
    },
    {
      concept: 'Criterios de aceptación',
      ado: 'Microsoft.VSTS.Common.AcceptanceCriteria',
      jira: 'Sin campo propio',
      conversion: 'En Jira suelen ir dentro de la descripción. Se copian a mano al crear el ítem.',
      situation: 'no-equivalent',
    },
    {
      concept: 'Asignado',
      ado: 'System.AssignedTo',
      jira: 'assignee',
      conversion:
        'Las cuentas son distintas en cada lado. Hace falta una tabla de personas, o no igualarlo.',
      situation: 'undecided',
    },
    {
      concept: 'Etiquetas',
      ado: 'System.Tags',
      jira: 'labels',
      conversion: 'Lista tal cual.',
      situation: 'same',
    },
  ],
  priority: [
    { jira: 'Highest', ado: '1' },
    { jira: 'High', ado: '2' },
    { jira: 'Medium', ado: '3' },
    { jira: 'Low', ado: '4', note: 'Dos niveles de Jira caen en el 4' },
    { jira: 'Lowest', ado: '4', note: 'No se distingue de Low' },
  ],
  types: [
    { jira: 'Historia', ado: 'Product Backlog Item' },
    { jira: 'Bug', ado: 'Bug' },
    { jira: 'Subtarea', ado: 'Task' },
    {
      jira: 'Epic',
      ado: 'Sin equivalencia (por decidir: Epic o Feature)',
      note: 'No entra en el emparejado',
    },
  ],
};

const DOUBTFUL_CANDIDATES = 2;

/** Scenario parejas-dudosas: no proposal is a clear match and each has rivals. */
const DOUBTFUL: MatchingOverview = {
  ...MATCHING,
  proposals: MATCHING.proposals.map((p) => ({
    ...p,
    confidence: 'medium',
    otherCandidates: DOUBTFUL_CANDIDATES,
  })),
};

export function createDemoJiraLink({ doubtfulPairs = false } = {}): JiraLinkPort {
  const dictionaries = clone(DICTIONARIES);
  const matching = doubtfulPairs ? DOUBTFUL : MATCHING;
  return {
    matching: () => delay(clone(matching)),
    linkedPairs: (scope: CoherenceScope) =>
      delay(clone(LINKED.filter((p) => scope === 'all-open' || p.inCurrentSprint))),
    dictionary: (kind) => delay(clone(dictionaries[kind])),
    saveDictionary: (dictionary) => {
      dictionaries[dictionary.pairKind] = clone(dictionary);
      return delay(clone(dictionary), 300);
    },
    fieldMap: () => delay(clone(FIELD_MAP)),
  };
}
