import type { PersonCapacity } from '../domain/capacity';
import type { Candidate } from '../domain/compose';

export type ProjectKey = 'cs-level' | 'operations' | 'i2' | 'airlines';

export const PROJECT_LABEL: Record<ProjectKey, string> = {
  'cs-level': 'CS Level · airpricing',
  operations: 'Operations · airpricing',
  i2: 'I2 · Iberia Express',
  airlines: 'Airlines · Iberia Express',
};

export interface SprintRef {
  readonly id: string;
  readonly name: string;
  readonly workingDays: number;
}

export interface ProjectSprints {
  readonly current: SprintRef;
  readonly next: SprintRef;
  /** Workflow states read from the project (never assumed). */
  readonly states: readonly string[];
  readonly openStates: readonly string[];
}

export interface RolloverParams {
  readonly project: ProjectKey;
  readonly mode: 'rollover' | 'clone';
  readonly sourceSprintId: string;
  readonly carryStates: readonly string[];
  readonly exceptions: readonly number[];
}

export interface RolloverPreview {
  readonly byType: readonly {
    readonly type: string;
    readonly move: number;
    readonly stay: number;
  }[];
}

export interface TeamCapacity {
  readonly sprint: SprintRef;
  readonly people: readonly PersonCapacity[];
  readonly unestimatedItems: number;
}

export interface ComposeInput {
  readonly sprint: SprintRef;
  readonly teamCapacityHours: number;
  readonly committedHours: number;
  readonly candidates: readonly Candidate[];
  readonly orderRule: string;
}

export interface ParentItem {
  readonly id: number;
  readonly title: string;
  readonly type: string;
  readonly jiraKey: string | null;
  readonly estimateHours: number;
  readonly description: string;
  readonly acceptanceCriteria: readonly string[];
  readonly owner: string;
}

export interface TaskProposal {
  readonly id: string;
  readonly title: string;
  readonly assignee: string;
  readonly similarClosedHours: readonly number[];
}

export interface SprintPort {
  sprints(project: ProjectKey): Promise<ProjectSprints>;
  rolloverPreview(params: RolloverParams): Promise<RolloverPreview>;
  capacity(project: ProjectKey, sprintId: string): Promise<TeamCapacity>;
  composeInput(project: ProjectKey): Promise<ComposeInput>;
  parents(project: ProjectKey): Promise<readonly ParentItem[]>;
  proposeTasks(parentId: number): Promise<readonly TaskProposal[]>;
}
