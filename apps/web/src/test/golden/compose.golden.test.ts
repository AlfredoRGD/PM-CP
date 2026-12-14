import golden from '../../../../../docs/golden/compose.json';
import { compose, type Candidate } from '../../sprint/domain/compose';

/** Golden files carry only what the rule reads; the rest of a candidate is display data. */
const candidate = (c: { id: string; estimateHours: number; internal: boolean }): Candidate => ({
  ...c,
  title: c.id,
  type: 'PBI',
  reference: c.id,
  priority: c.internal ? null : 'High',
});

describe('REQ-API-004 golden cases · sprint composition', () => {
  for (const { name, input, expected } of golden.cases) {
    it(`REQ-API-004 ${name}`, () => {
      const overrides = new Map<string, boolean>(Object.entries(input.overrides));
      const result = compose(input.candidates.map(candidate), input.freeHours, overrides);
      expect(result.rows.map((r) => r.fit)).toEqual(expected.fit);
      expect(result.selectedHours).toBe(expected.selectedHours);
      expect(result.marginHours).toBe(expected.marginHours);
    });
  }
});
