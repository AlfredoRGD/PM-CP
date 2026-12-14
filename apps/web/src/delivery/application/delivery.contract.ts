import { unless, type Contract } from '../../shared/application/contract';
import type { DeliveryPort } from './ports';

const PROJECT = 'CS Level';

/** REQ-API-001: what any DeliveryPort adapter must guarantee. */
export const DELIVERY_CONTRACT: Contract<DeliveryPort> = {
  'deliveries belong to the requested project': async (port) => {
    const deliveries = await port.deliveries(PROJECT);
    return [
      ...unless(deliveries.length > 0, 'no deliveries'),
      ...deliveries.filter((d) => d.project !== PROJECT).map((d) => `${d.id} is elsewhere`),
    ];
  },
  'items of a delivery are unique and a Jira key is never blank': async (port) => {
    const [first] = await port.deliveries(PROJECT);
    if (first === undefined) return ['no delivery to read'];
    const items = await port.items(first.id);
    return [
      ...unless(new Set(items.map((i) => i.adoId)).size === items.length, 'duplicate items'),
      ...items.filter((i) => i.jira?.key === '').map((i) => `${i.adoId} has an empty Jira key`),
    ];
  },
};
