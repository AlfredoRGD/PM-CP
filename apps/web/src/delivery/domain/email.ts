import { checkItem, type Delivery, type DeliveryItem } from './delivery';

export type Audience = 'client' | 'team';
export type Language = 'es' | 'en';

export interface EmailDraft {
  readonly subject: string;
  readonly body: string;
}

const TEXT = {
  es: {
    subject: (d: Delivery) => `Delivery ${d.name}: qué entra el ${d.deployDate}`,
    hello: 'Hola:',
    intro: (d: Delivery) =>
      `El ${d.deployDate} desplegamos en producción la delivery ${d.name}. Esto es lo que entra.`,
    features: 'Funcionalidad nueva',
    fixes: 'Correcciones',
    excluded: 'No entra en esta entrega',
    stillOpen: 'todavía en curso',
    bye: 'Un saludo,',
  },
  en: {
    subject: (d: Delivery) => `Delivery ${d.name}: what ships on ${d.deployDate}`,
    hello: 'Hello,',
    intro: (d: Delivery) =>
      `On ${d.deployDate} we deploy delivery ${d.name} to production. This is what it includes.`,
    features: 'New functionality',
    fixes: 'Fixes',
    excluded: 'Not in this delivery',
    stillOpen: 'still in progress',
    bye: 'Best regards,',
  },
} as const;

/** Line for one item: Jira key and title for the client, Azure DevOps number and title for the team. */
function label(item: DeliveryItem, audience: Audience): string | null {
  if (audience === 'team') return `${item.adoId} · ${item.title}`;
  return item.jira === null ? null : `${item.jira.key} · ${item.jira.title}`;
}

function section(title: string, lines: readonly (string | null)[]): string[] {
  const present = lines.filter((l): l is string => l !== null);
  return present.length === 0 ? [] : ['', title, ...present.map((l) => `- ${l}`)];
}

/**
 * Draft announcing what goes in a delivery. Client drafts omit internal work (no Jira key)
 * and items without a relation to the delivery (REQ-DEL-001). The console never sends it.
 */
export interface EmailRequest {
  readonly delivery: Delivery;
  readonly items: readonly DeliveryItem[];
  readonly audience: Audience;
  readonly language: Language;
  readonly signature: string;
}

export function draftEmail({
  delivery,
  items,
  audience,
  language,
  signature,
}: EmailRequest): EmailDraft {
  const t = TEXT[language];
  const ready = items.filter((i) => checkItem(i) === 'ready');
  const open = items.filter((i) => checkItem(i) === 'in-progress');
  const body = [
    t.hello,
    '',
    t.intro(delivery),
    ...section(
      t.features,
      ready.filter((i) => i.type === 'PBI').map((i) => label(i, audience)),
    ),
    ...section(
      t.fixes,
      ready.filter((i) => i.type === 'Bug').map((i) => label(i, audience)),
    ),
    ...section(
      t.excluded,
      open.map((i) => {
        const l = label(i, audience);
        return l === null ? null : `${l}, ${t.stillOpen}`;
      }),
    ),
    '',
    t.bye,
    signature,
  ].join('\n');
  return { subject: t.subject(delivery), body };
}
