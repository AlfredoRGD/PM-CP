import golden from '../../../../../docs/golden/delivery-check.json';
import { checkItem, type DeliveryItem, type DeliveryLink } from '../../delivery/domain/delivery';

const item = (link: string, finished: boolean): DeliveryItem => ({
  adoId: 1,
  title: 'Ítem (ejemplo)',
  type: 'PBI',
  state: finished ? 'Done' : 'Committed',
  jira: null,
  link: link as DeliveryLink,
  finished,
});

describe('REQ-API-004 golden cases · delivery check', () => {
  for (const { name, input, expected } of golden.cases) {
    it(`REQ-API-004 ${name}`, () => {
      expect(checkItem(item(input.link, input.finished))).toBe(expected);
    });
  }
});
