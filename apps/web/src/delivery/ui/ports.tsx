import { createPortContext } from '../../shared/ui/portContext';
import type { DeliveryPort } from '../application/ports';

export const [DeliveryPortProvider, useDeliveryPort] =
  createPortContext<DeliveryPort>('DeliveryPort');
