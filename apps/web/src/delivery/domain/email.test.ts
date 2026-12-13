import type { Delivery, DeliveryItem } from './delivery';
import { checkItem } from './delivery';
import { draftEmail } from './email';

const delivery: Delivery = {
  id: 'd1',
  name: 'R-12',
  deployDate: '18/12/2026',
  project: 'CS Level',
};
const items: DeliveryItem[] = [
  {
    adoId: 5132,
    title: 'Detalle PNR',
    type: 'PBI',
    state: 'Done',
    jira: { key: 'J-214', title: 'Vista de detalle de PNR' },
    link: 'child',
    finished: true,
  },
  {
    adoId: 5151,
    title: 'Panel: filtro',
    type: 'Bug',
    state: 'Done',
    jira: { key: 'J-230', title: 'Filtro por cola' },
    link: 'related',
    finished: true,
  },
  {
    adoId: 5174,
    title: 'Corte al transferir',
    type: 'Bug',
    state: 'Committed',
    jira: { key: 'J-240', title: 'Corte de llamadas' },
    link: 'child',
    finished: false,
  },
  {
    adoId: 5166,
    title: 'SDK de telefonía',
    type: 'PBI',
    state: 'Done',
    jira: null,
    link: 'missing',
    finished: true,
  },
  {
    adoId: 5180,
    title: 'Refactor interno',
    type: 'PBI',
    state: 'Done',
    jira: null,
    link: 'child',
    finished: true,
  },
];

describe('REQ-DEL-001 delivery email draft', () => {
  it('REQ-DEL-001 client draft uses Jira keys and omits internal work', () => {
    const { subject, body } = draftEmail({
      delivery,
      items,
      audience: 'client',
      language: 'es',
      signature: 'Alfred',
    });
    expect(subject).toBe('Delivery R-12: qué entra el 18/12/2026');
    expect(body).toContain('- J-214 · Vista de detalle de PNR');
    expect(body).toContain('Correcciones\n- J-230 · Filtro por cola');
    expect(body).toContain('- J-240 · Corte de llamadas, todavía en curso');
    expect(body).not.toContain('5166');
    expect(body).not.toContain('Refactor interno');
    expect(body).not.toContain('5132');
  });
  it('REQ-DEL-001 team draft uses Azure DevOps numbers and includes internal work', () => {
    const { body } = draftEmail({
      delivery,
      items,
      audience: 'team',
      language: 'en',
      signature: 'Alfred',
    });
    expect(body).toContain('- 5180 · Refactor interno');
    expect(body).toContain('New functionality');
    expect(body).not.toContain('J-214');
  });
  it('REQ-DEL-001 items without relation to the delivery are flagged, not mailed', () => {
    expect(checkItem(items[3]!)).toBe('missing-relation');
    expect(
      draftEmail({ delivery, items, audience: 'team', language: 'es', signature: 'A' }).body,
    ).not.toContain('5166');
  });
});
