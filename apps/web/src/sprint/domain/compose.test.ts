import { compose, type Candidate } from './compose';

const c = (id: string, estimateHours: number, internal = false): Candidate => ({
  id,
  title: id,
  type: 'PBI',
  reference: id,
  priority: internal ? null : 'High',
  estimateHours,
  internal,
});
const candidates = [
  c('1', 24),
  c('2', 40),
  c('3', 12),
  c('4', 32),
  c('5', 28),
  c('6', 16),
  c('7', 20, true),
];

describe('REQ-SPR-002 compose the sprint against capacity', () => {
  it('REQ-SPR-002 reproduces the prototype cut: 136 h selected, 4 h margin', () => {
    const result = compose(candidates, 140);
    expect(result.selectedHours).toBe(136);
    expect(result.marginHours).toBe(4);
    expect(result.rows.map((r) => r.fit)).toEqual([
      'in',
      'in',
      'in',
      'in',
      'in',
      'no-fit',
      'decide',
    ]);
  });
  it('REQ-SPR-002 manual overrides recalculate the cumulative', () => {
    const result = compose(
      candidates,
      140,
      new Map([
        ['2', false],
        ['6', true],
      ]),
    );
    expect(result.rows[1]!.selected).toBe(false);
    expect(result.selectedHours).toBe(24 + 12 + 32 + 28 + 16);
    expect(result.rows[5]!.fit).toBe('in');
  });
  it('REQ-SPR-002 internal work is never auto-selected', () => {
    expect(compose([c('x', 1, true)], 100).rows[0]!.selected).toBe(false);
    expect(compose([c('x', 1, true)], 100, new Map([['x', true]])).selectedHours).toBe(1);
  });
  it('REQ-SPR-002 margin can be negative when the user forces items in', () => {
    expect(compose([c('a', 50)], 40, new Map([['a', true]])).marginHours).toBe(-10);
  });
});
