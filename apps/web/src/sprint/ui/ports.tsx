import { createPortContext } from '../../shared/ui/portContext';
import type { SprintPort } from '../application/ports';

export const [SprintPortProvider, useSprintPort] = createPortContext<SprintPort>('SprintPort');
