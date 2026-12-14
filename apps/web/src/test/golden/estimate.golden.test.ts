import golden from '../../../../../docs/golden/estimate.json';
import { estimateFrom } from '../../sprint/domain/estimate';

describe('REQ-API-004 golden cases · task estimate', () => {
  for (const { name, input, expected } of golden.cases) {
    it(`REQ-API-004 ${name}`, () => {
      const { hours, supported } = estimateFrom(input);
      expect({ hours, supported }).toEqual(expected);
    });
  }
});
