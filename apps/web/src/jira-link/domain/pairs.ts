export interface JiraIssueRef {
  readonly key: string;
  readonly type: string;
  readonly state: string;
  readonly priority: string;
  readonly title: string;
}

export interface AdoItemRef {
  readonly id: number;
  readonly type: string;
  readonly state: string;
  readonly priority: number | null;
  readonly title: string;
}

export type Confidence = 'high' | 'medium';

export interface PairProposal {
  readonly jira: JiraIssueRef;
  readonly ado: AdoItemRef;
  readonly confidence: Confidence;
  readonly rationale: string;
  readonly otherCandidates: number;
}

export interface MatchingOverview {
  readonly proposals: readonly PairProposal[];
  readonly onlyInJira: readonly JiraIssueRef[];
  readonly onlyInAdo: readonly AdoItemRef[];
}

export type Decision = 'confirmed' | 'rejected';

/** Pairs to link: only those the user explicitly confirmed. Nothing is linked by default. */
export function confirmedPairs(
  proposals: readonly PairProposal[],
  decisions: ReadonlyMap<string, Decision>,
): PairProposal[] {
  return proposals.filter((p) => decisions.get(p.jira.key) === 'confirmed');
}
