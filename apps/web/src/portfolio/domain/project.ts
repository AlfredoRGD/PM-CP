export type ProjectId = 'cs-level' | 'operations' | 'i2' | 'airlines';

export interface ProjectSummary {
  readonly id: ProjectId;
  readonly name: string;
  readonly description: string;
  readonly organization: 'airpricing' | 'Iberia Express';
  readonly currentSprint: string;
  readonly capacityHours: number;
  readonly estimatedHours: number;
  /** Only CS Level has a Jira counterpart (Rambla). */
  readonly jira: { readonly name: string; readonly unpairedItems: number } | null;
}

export type Load = 'free' | 'exact' | 'over';

/** Free capacity versus estimated work assigned in the sprint. */
export function loadOf(project: Pick<ProjectSummary, 'capacityHours' | 'estimatedHours'>): Load {
  if (project.estimatedHours > project.capacityHours) return 'over';
  return project.estimatedHours === project.capacityHours ? 'exact' : 'free';
}
