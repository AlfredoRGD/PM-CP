/** Every console screen with its board in docs/prototype (REQ-UI-050). */
export const SCREENS = [
  {
    board: 'Main',
    path: '/login',
    signedIn: false,
    heading: 'Inicia sesión con tu cuenta de Airplane Solutions',
  },
  { board: 'Panel', path: '/', signedIn: true, heading: 'Tus cuatro proyectos' },
  { board: 'Conexiones', path: '/conexiones', signedIn: true, heading: 'Conexiones y permisos' },
  { board: 'Igualacion', path: '/jira/igualacion', signedIn: true, heading: 'Igualación de ítems' },
  { board: 'Estados', path: '/jira/coherencia', signedIn: true, heading: 'Coherencia de estados' },
  {
    board: 'Diccionario',
    path: '/jira/diccionario',
    signedIn: true,
    heading: 'Diccionario de estados',
  },
  { board: 'Campos', path: '/jira/campos', signedIn: true, heading: 'Homologación de campos' },
  { board: 'Sprints', path: '/sprint/generar', signedIn: true, heading: 'Generar sprint' },
  {
    board: 'Capacidad',
    path: '/sprint/capacidad',
    signedIn: true,
    heading: 'Capacidad del equipo',
  },
  { board: 'Conformar', path: '/sprint/conformar', signedIn: true, heading: 'Conformar el sprint' },
  {
    board: 'NuevosItems',
    path: '/sprint/nuevos',
    signedIn: true,
    heading: 'Nuevos ítems y tareas',
  },
  { board: 'Delivery', path: '/delivery', signedIn: true, heading: 'Delivery y aviso' },
  { board: 'Plan', path: '/planes', signedIn: true, heading: 'Planes y registro' },
] as const;

export const urlOf = (screen: (typeof SCREENS)[number]) =>
  screen.signedIn ? `${screen.path}?sesion=1` : screen.path;
