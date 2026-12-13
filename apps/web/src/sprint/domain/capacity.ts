import { sum } from '../../shared/domain/hours';

export interface PersonCapacity {
  readonly person: string;
  readonly daysOff: number;
  readonly hoursPerDay: number;
  /** Sum of Remaining Work of the person's tasks in the sprint. */
  readonly assignedHours: number;
}

export interface CapacityLine extends PersonCapacity {
  readonly capacityHours: number;
  readonly balanceHours: number;
}

/** Capacity = (working days − own days off − team days off) × hours per day. */
export function capacityOf(person: PersonCapacity, workingDays: number, teamDaysOff = 0): number {
  const days = Math.max(0, workingDays - person.daysOff - teamDaysOff);
  return days * person.hoursPerDay;
}

export function capacityLines(
  people: readonly PersonCapacity[],
  workingDays: number,
  teamDaysOff = 0,
): CapacityLine[] {
  return people.map((p) => {
    const capacityHours = capacityOf(p, workingDays, teamDaysOff);
    return { ...p, capacityHours, balanceHours: capacityHours - p.assignedHours };
  });
}

export interface TeamTotals {
  readonly daysOff: number;
  readonly capacityHours: number;
  readonly assignedHours: number;
  readonly balanceHours: number;
}

export function teamTotals(lines: readonly CapacityLine[]): TeamTotals {
  const capacityHours = sum(lines.map((l) => l.capacityHours));
  const assignedHours = sum(lines.map((l) => l.assignedHours));
  return {
    daysOff: sum(lines.map((l) => l.daysOff)),
    capacityHours,
    assignedHours,
    balanceHours: capacityHours - assignedHours,
  };
}

export function balanceLabel(balanceHours: number): string {
  if (balanceHours === 0) return 'Justo';
  return balanceHours > 0 ? `Sobran ${balanceHours} h` : `Faltan ${-balanceHours} h`;
}
