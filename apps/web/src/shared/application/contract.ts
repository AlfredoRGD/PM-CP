/**
 * A port contract is a list of checks that return what is wrong (empty = compliant).
 * Returning violations instead of asserting lets a test prove a broken adapter fails (REQ-API-001).
 */
export type ContractCheck<Port> = (port: Port) => Promise<readonly string[]>;

export type Contract<Port> = Readonly<Record<string, ContractCheck<Port>>>;

/** Checks run one after another: they share one adapter, and adapters keep state (plans, audit). */
export async function violationsOf<Port>(contract: Contract<Port>, port: Port): Promise<string[]> {
  const violations: string[] = [];
  for (const [rule, check] of Object.entries(contract)) {
    violations.push(...(await check(port)).map((v) => `${rule}: ${v}`));
  }
  return violations;
}

/** Turns a failed expectation into a violation message. */
export function unless(condition: boolean, violation: string): string[] {
  return condition ? [] : [violation];
}

/** Adapters signal refusal by rejecting the promise, as a failed HTTP request would. */
export function rejects(action: () => Promise<unknown>): Promise<boolean> {
  return action().then(
    () => false,
    () => true,
  );
}
