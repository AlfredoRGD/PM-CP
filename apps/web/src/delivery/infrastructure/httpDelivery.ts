import { segment, type HttpClient } from '../../shared/infrastructure/http';
import type { DeliveryPort } from '../application/ports';

export function createHttpDelivery(http: HttpClient): DeliveryPort {
  return {
    deliveries: (project) => http.get('/deliveries', { project }),
    items: (deliveryId) => http.get(`/deliveries/${segment(deliveryId)}/items`),
  };
}
