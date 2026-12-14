import { createPortContext } from '../../shared/ui/portContext';
import type { ChangePlanPort } from '../application/ports';

export const [ChangePlanPortProvider, useChangePlanPort] =
  createPortContext<ChangePlanPort>('ChangePlanPort');
