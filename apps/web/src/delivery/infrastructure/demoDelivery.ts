import { clone, delay } from '../../shared/infrastructure/delay';
import type { DeliveryPort } from '../application/ports';
import type { Delivery, DeliveryItem } from '../domain/delivery';

const DELIVERIES: readonly Delivery[] = [
  { id: 'd-r12', name: 'R-12 (ejemplo)', deployDate: '18/12/2026', project: 'CS Level' },
];

const ITEMS: readonly DeliveryItem[] = [
  {
    adoId: 5132,
    title: 'Vista de detalle de PNR para el agente',
    type: 'PBI',
    state: 'Done',
    jira: { key: 'J-214', title: 'Vista de detalle de PNR para el agente' },
    link: 'child',
    finished: true,
  },
  {
    adoId: 5140,
    title: 'KPI de llamadas atendidas por franja',
    type: 'PBI',
    state: 'Done',
    jira: { key: 'J-221', title: 'KPI de llamadas atendidas por franja' },
    link: 'child',
    finished: true,
  },
  {
    adoId: 5151,
    title: 'Panel: se pierde el filtro al recargar',
    type: 'Bug',
    state: 'Done',
    jira: { key: 'J-230', title: 'El filtro por cola no guarda la selección' },
    link: 'related',
    finished: true,
  },
  {
    adoId: 5174,
    title: 'Corte de llamadas al transferir',
    type: 'Bug',
    state: 'Committed',
    jira: { key: 'J-240', title: 'Corte de llamadas al transferir' },
    link: 'child',
    finished: false,
  },
  {
    adoId: 5166,
    title: 'Subir la versión del SDK de telefonía',
    type: 'PBI',
    state: 'Done',
    jira: null,
    link: 'missing',
    finished: true,
  },
];

/** Scenario delivery-incompleta: a second PBI is still in progress. */
const INCOMPLETE_ITEMS: readonly DeliveryItem[] = ITEMS.map((i) =>
  i.adoId === 5140 ? { ...i, state: 'Committed', finished: false } : i,
);

export function createDemoDelivery({ incomplete = false } = {}): DeliveryPort {
  const items = incomplete ? INCOMPLETE_ITEMS : ITEMS;
  return {
    deliveries: (project) => delay(clone(DELIVERIES.filter((d) => d.project === project))),
    items: () => delay(clone(items)),
  };
}
