import type { Contract } from '../shared/application/contract';

interface ContractSuite<Port> {
  readonly portName: string;
  readonly contract: Contract<Port>;
  readonly adapterName: string;
  readonly make: () => Port;
}

/** Runs every check of a contract against a fresh adapter (REQ-API-001). */
export function describeContract<Port>({
  portName,
  contract,
  adapterName,
  make,
}: ContractSuite<Port>) {
  describe(`REQ-API-001 ${portName} contract · ${adapterName}`, () => {
    for (const [rule, check] of Object.entries(contract)) {
      it(`REQ-API-001 ${rule}`, async () => {
        expect(await check(make())).toEqual([]);
      });
    }
  });
}
