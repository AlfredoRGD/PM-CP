import golden from '../../../../../docs/golden/capacity.json';
import { capacityLines, teamTotals } from '../../sprint/domain/capacity';

describe('REQ-API-004 golden cases · capacity', () => {
  for (const { name, input, expected } of golden.cases) {
    it(`REQ-API-004 ${name}`, () => {
      const lines = capacityLines(input.people, input.workingDays, input.teamDaysOff);
      expect(lines.map((l) => l.balanceHours)).toEqual(expected.balanceHours);
      expect(teamTotals(lines)).toEqual(expected.totals);
    });
  }
});
