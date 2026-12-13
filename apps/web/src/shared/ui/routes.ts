/** Single source of truth for screen paths (docs/specs/SPEC-UI-1). */
export const ROUTES = {
  login: '/login',
  home: '/',
  connections: '/conexiones',
  matching: '/jira/igualacion',
  stateCoherence: '/jira/coherencia',
  stateDictionary: '/jira/diccionario',
  fieldMap: '/jira/campos',
  sprintGenerate: '/sprint/generar',
  capacity: '/sprint/capacidad',
  sprintCompose: '/sprint/conformar',
  newTasks: '/sprint/nuevos',
  delivery: '/delivery',
  plans: '/planes',
} as const;

export type RoutePath = (typeof ROUTES)[keyof typeof ROUTES];

export interface NavEntry {
  readonly label: string;
  readonly to: RoutePath;
}
export interface NavGroup {
  readonly label: string | null;
  readonly entries: readonly NavEntry[];
}

export const NAVIGATION: readonly NavGroup[] = [
  { label: null, entries: [{ label: 'Inicio', to: ROUTES.home }] },
  {
    label: 'Rambla y Jira',
    entries: [
      { label: 'Igualación de ítems', to: ROUTES.matching },
      { label: 'Coherencia de estados', to: ROUTES.stateCoherence },
      { label: 'Diccionario de estados', to: ROUTES.stateDictionary },
      { label: 'Homologación de campos', to: ROUTES.fieldMap },
    ],
  },
  {
    label: 'Sprint',
    entries: [
      { label: 'Generar sprint', to: ROUTES.sprintGenerate },
      { label: 'Capacidad', to: ROUTES.capacity },
      { label: 'Conformar sprint', to: ROUTES.sprintCompose },
      { label: 'Nuevos ítems y tareas', to: ROUTES.newTasks },
    ],
  },
  { label: 'Entrega', entries: [{ label: 'Delivery y aviso', to: ROUTES.delivery }] },
  {
    label: 'Sistema',
    entries: [
      { label: 'Planes y registro', to: ROUTES.plans },
      { label: 'Conexiones', to: ROUTES.connections },
    ],
  },
];
