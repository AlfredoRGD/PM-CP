/** Simulated latency for demo adapters, so loading states are visible. */
export function delay<T>(value: T, ms = 150): Promise<T> {
  return new Promise((resolve) => setTimeout(() => resolve(value), ms));
}

export function clone<T>(value: T): T {
  return structuredClone(value);
}
