import { loadOf } from './project';

describe('REQ-UI-005 project load', () => {
  it('REQ-UI-005 flags a project whose estimate exceeds capacity', () => {
    expect(loadOf({ capacityHours: 100, estimatedHours: 120 })).toBe('over');
    expect(loadOf({ capacityHours: 100, estimatedHours: 100 })).toBe('exact');
    expect(loadOf({ capacityHours: 100, estimatedHours: 80 })).toBe('free');
  });
});
