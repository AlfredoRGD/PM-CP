import { createPortContext } from '../../shared/ui/portContext';
import type { JiraLinkPort } from '../application/ports';

export const [JiraLinkPortProvider, useJiraLinkPort] =
  createPortContext<JiraLinkPort>('JiraLinkPort');
