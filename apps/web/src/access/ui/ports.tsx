import { createPortContext } from '../../shared/ui/portContext';
import type { ConnectionsPort, SessionPort } from '../application/ports';

export const [SessionPortProvider, useSessionPort] = createPortContext<SessionPort>('SessionPort');
export const [ConnectionsPortProvider, useConnectionsPort] =
  createPortContext<ConnectionsPort>('ConnectionsPort');
