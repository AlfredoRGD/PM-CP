import type { HttpClient } from '../../shared/infrastructure/http';
import type { PortfolioPort } from '../application/ports';

export function createHttpPortfolio(http: HttpClient): PortfolioPort {
  return { listProjects: () => http.get('/portfolio/projects') };
}
