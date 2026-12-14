import { createPortContext } from '../../shared/ui/portContext';
import type { PortfolioPort } from '../application/ports';

export const [PortfolioPortProvider, usePortfolioPort] =
  createPortContext<PortfolioPort>('PortfolioPort');
