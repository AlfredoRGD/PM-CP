export type DeliveryLink = 'child' | 'related' | 'missing';

export interface DeliveryItem {
  readonly adoId: number;
  readonly title: string;
  readonly type: 'PBI' | 'Bug';
  readonly state: string;
  /** Jira counterpart (CS Level only). Null = internal work, never shown to the client. */
  readonly jira: { readonly key: string; readonly title: string } | null;
  readonly link: DeliveryLink;
  readonly finished: boolean;
}

export interface Delivery {
  readonly id: string;
  readonly name: string;
  readonly deployDate: string;
  readonly project: string;
}

export type ItemCheck = 'ready' | 'in-progress' | 'missing-relation';

export function checkItem(item: DeliveryItem): ItemCheck {
  if (item.link === 'missing') return 'missing-relation';
  return item.finished ? 'ready' : 'in-progress';
}

export function readyItems(items: readonly DeliveryItem[]): DeliveryItem[] {
  return items.filter((i) => checkItem(i) === 'ready');
}
