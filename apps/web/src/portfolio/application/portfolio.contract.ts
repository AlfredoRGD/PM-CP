import { unless, type Contract } from '../../shared/application/contract';
import type { PortfolioPort } from './ports';

/** REQ-API-001: what any PortfolioPort adapter must guarantee. */
export const PORTFOLIO_CONTRACT: Contract<PortfolioPort> = {
  'projects have unique ids, a name and non-negative hours': async (port) => {
    const projects = await port.listProjects();
    return [
      ...unless(projects.length > 0, 'no projects'),
      ...unless(new Set(projects.map((p) => p.id)).size === projects.length, 'duplicate ids'),
      ...projects.flatMap((p) => [
        ...unless(p.name.trim() !== '', `${p.id} has no name`),
        ...unless(p.capacityHours >= 0 && p.estimatedHours >= 0, `${p.id} has negative hours`),
      ]),
    ];
  },
};
