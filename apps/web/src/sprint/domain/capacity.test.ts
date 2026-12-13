import { balanceLabel, capacityLines, capacityOf, teamTotals } from './capacity';

const people = [
  { person: 'Persona A', daysOff: 0, hoursPerDay: 6, assignedHours: 52 },
  { person: 'Persona B', daysOff: 2, hoursPerDay: 6, assignedHours: 55 },
  { person: 'Persona C', daysOff: 1, hoursPerDay: 6, assignedHours: 30 },
  { person: 'Persona D', daysOff: 0, hoursPerDay: 4, assignedHours: 40 },
];

describe('REQ-SPR-001 capacity per person and team', () => {
  it('REQ-SPR-001 capacity subtracts own and team days off', () => {
    expect(capacityOf(people[1]!, 10)).toBe(48);
    expect(capacityOf(people[1]!, 10, 1)).toBe(42);
    expect(capacityOf({ ...people[0]!, daysOff: 12 }, 10)).toBe(0);
  });
  it('REQ-SPR-001 reproduces the prototype example: team has 25 h spare', () => {
    const lines = capacityLines(people, 10);
    expect(lines.map((l) => balanceLabel(l.balanceHours))).toEqual([
      'Sobran 8 h',
      'Faltan 7 h',
      'Sobran 24 h',
      'Justo',
    ]);
    expect(teamTotals(lines)).toEqual({
      daysOff: 3,
      capacityHours: 202,
      assignedHours: 177,
      balanceHours: 25,
    });
  });
});
