import type { ProjectSummary } from '../domain/project';

export interface PortfolioPort {
  listProjects(): Promise<readonly ProjectSummary[]>;
}
