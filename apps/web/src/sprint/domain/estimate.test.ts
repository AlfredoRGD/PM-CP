import { estimateFrom, median } from './estimate';

describe('REQ-UI-023 task estimates', () => {
  it('REQ-UI-023 proposes the median of similar closed tasks', () => {
    expect(estimateFrom([5, 6, 8]).hours).toBe(6);
    expect(estimateFrom([3, 4, 4, 6])).toEqual({
      hours: 4,
      supported: true,
      references: [3, 4, 4, 6],
    });
    expect(median([8, 12])).toBe(10);
  });
  it('REQ-UI-023 marks an estimate without enough references as unsupported', () => {
    expect(estimateFrom([]).supported).toBe(false);
    expect(estimateFrom([]).hours).toBeNull();
    expect(estimateFrom([7]).supported).toBe(false);
  });
});
