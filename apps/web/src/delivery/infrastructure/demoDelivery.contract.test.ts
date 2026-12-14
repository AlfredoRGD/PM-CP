import { violationsOf } from '../../shared/application/contract';
import { describeContract } from '../../test/describeContract';
import { DELIVERY_CONTRACT } from '../application/delivery.contract';
import type { DeliveryPort } from '../application/ports';
import { createDemoDelivery } from './demoDelivery';

describeContract({
  portName: 'DeliveryPort',
  contract: DELIVERY_CONTRACT,
  adapterName: 'demo',
  make: () => createDemoDelivery(),
});
describeContract({
  portName: 'DeliveryPort',
  contract: DELIVERY_CONTRACT,
  adapterName: 'demo delivery-incompleta',
  make: () => createDemoDelivery({ incomplete: true }),
});

describe('REQ-API-001 negative control', () => {
  it('REQ-API-001 a delivery from another project breaks the contract', async () => {
    const demo = createDemoDelivery();
    const leaky: DeliveryPort = {
      ...demo,
      deliveries: async (project) =>
        (await demo.deliveries(project)).map((d) => ({ ...d, project: 'Operations' })),
    };
    expect(await violationsOf(DELIVERY_CONTRACT, leaky)).toEqual([
      'deliveries belong to the requested project: d-r12 is elsewhere',
    ]);
  });
});
