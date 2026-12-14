import type { Delivery, DeliveryItem } from '../domain/delivery';

export interface DeliveryPort {
  deliveries(project: string): Promise<readonly Delivery[]>;
  items(deliveryId: string): Promise<readonly DeliveryItem[]>;
}
