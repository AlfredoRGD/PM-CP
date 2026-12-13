import { clone, delay } from '../../shared/infrastructure/delay';
import type { PortfolioPort } from '../application/ports';
import type { ProjectSummary } from '../domain/project';

const PROJECTS: readonly ProjectSummary[] = [
  {
    id: 'cs-level',
    name: 'CS Level',
    description: 'Rambla · cliente LEVEL',
    organization: 'airpricing',
    currentSprint: 'Sprint 25 (ejemplo)',
    capacityHours: 202,
    estimatedHours: 177,
    jira: { name: 'Rambla', unpairedItems: 4 },
  },
  {
    id: 'operations',
    name: 'Operations',
    description: 'Equipo de operaciones',
    organization: 'airpricing',
    currentSprint: 'Sprint 25 (ejemplo)',
    capacityHours: 120,
    estimatedHours: 126,
    jira: null,
  },
  {
    id: 'i2',
    name: 'I2',
    description: 'Iberia Express',
    organization: 'Iberia Express',
    currentSprint: 'Sprint 2026-25 (ejemplo)',
    capacityHours: 240,
    estimatedHours: 210,
    jira: null,
  },
  {
    id: 'airlines',
    name: 'Airlines',
    description: 'Iberia Express',
    organization: 'Iberia Express',
    currentSprint: 'Sprint 2026-25 (ejemplo)',
    capacityHours: 96,
    estimatedHours: 96,
    jira: null,
  },
];

export function createDemoPortfolio(): PortfolioPort {
  return { listProjects: () => delay(clone(PROJECTS)) };
}
