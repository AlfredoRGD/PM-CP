/** Hours are whole numbers in the console (Azure DevOps capacity and Remaining Work are hours). */
export function formatHours(hours: number): string {
  return `${hours} h`;
}

export function sum(values: readonly number[]): number {
  return values.reduce((total, value) => total + value, 0);
}
