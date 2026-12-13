import { Button, Field, Select, Textarea } from '@fluentui/react-components';
import { useQuery } from '@tanstack/react-query';
import { useState } from 'react';
import { useRequestPlan } from '../../change-plan/published/useRequestPlan';
import { AsyncView } from '../../shared/ui/AsyncView';
import { PageHeader } from '../../shared/ui/PageHeader';
import { StatusChip, type Tone } from '../../shared/ui/StatusChip';
import {
  checkItem,
  readyItems,
  type Delivery,
  type DeliveryItem,
  type ItemCheck,
} from '../domain/delivery';
import { draftEmail, type Audience, type Language } from '../domain/email';
import { useDeliveryPort } from './ports';

const PROJECTS = ['CS Level', 'Operations', 'I2', 'Airlines'] as const;
const SIGNATURE = 'Alfred';

const CHECK_VIEW: Record<ItemCheck, { tone: Tone; label: string; note?: string }> = {
  ready: { tone: 'success', label: 'Listo' },
  'in-progress': {
    tone: 'warning',
    label: 'Sigue en curso',
    note: 'Cuelga de la delivery pero no está terminado. Fuera del correo hasta que lo decidas.',
  },
  'missing-relation': {
    tone: 'danger',
    label: 'Falta la relación',
    note: 'Fusionado en SBX y sin enlace a la delivery.',
  },
};
const LINK_LABEL = {
  child: 'Cuelga de ella',
  related: 'Relacionado',
  missing: 'Sin relación',
} as const;

export function DeliveryPage() {
  const port = useDeliveryPort();
  const [project, setProject] = useState<string>('CS Level');
  const deliveries = useQuery({
    queryKey: ['deliveries', project],
    queryFn: () => port.deliveries(project),
  });
  return (
    <>
      <PageHeader
        title="Delivery y aviso"
        description="Qué cuelga de una delivery, qué le falta, y el borrador del correo para avisar de lo que entra. El correo no sale de la consola: lo copias o lo abres en tu programa de correo."
      />
      <div className="row">
        <Field label="Proyecto">
          <Select value={project} onChange={(_, d) => setProject(d.value)}>
            {PROJECTS.map((p) => (
              <option key={p}>{p}</option>
            ))}
          </Select>
        </Field>
      </div>
      <AsyncView
        query={deliveries}
        isEmpty={(d) => d.length === 0}
        emptyText={`${project} no tiene deliveries abiertas.`}
      >
        {(list) =>
          list[0] !== undefined && (
            <DeliveryView key={project} deliveries={list} initial={list[0]} />
          )
        }
      </AsyncView>
    </>
  );
}

function DeliveryView({
  deliveries,
  initial,
}: {
  deliveries: readonly Delivery[];
  initial: Delivery;
}) {
  const port = useDeliveryPort();
  const [deliveryId, setDeliveryId] = useState(initial.id);
  const delivery = deliveries.find((d) => d.id === deliveryId) ?? initial;
  const items = useQuery({
    queryKey: ['delivery-items', delivery.id],
    queryFn: () => port.items(delivery.id),
  });
  return (
    <>
      <div className="row">
        <Field label="Delivery">
          <Select value={deliveryId} onChange={(_, d) => setDeliveryId(d.value)}>
            {deliveries.map((d) => (
              <option key={d.id} value={d.id}>
                {d.name} · despliegue el {d.deployDate}
              </option>
            ))}
          </Select>
        </Field>
        <Button style={{ alignSelf: 'flex-end' }} onClick={() => void items.refetch()}>
          Volver a leer
        </Button>
      </div>
      <AsyncView
        query={items}
        isEmpty={(d) => d.length === 0}
        emptyText="No cuelga nada de esta delivery."
      >
        {(list) => (
          <>
            <ItemsTable delivery={delivery} items={list} />
            <EmailDraftPanel key={delivery.id} delivery={delivery} items={list} />
          </>
        )}
      </AsyncView>
    </>
  );
}

function ItemsTable({ delivery, items }: { delivery: Delivery; items: readonly DeliveryItem[] }) {
  const requestPlan = useRequestPlan();
  const ready = readyItems(items).length;
  return (
    <section className="section" aria-labelledby="content">
      <div className="row">
        <h2 id="content">Qué va en la delivery</h2>
        <StatusChip tone="success" label={`${ready} listos`} />
        <StatusChip tone="warning" label={`${items.length - ready} por revisar`} />
      </div>
      <div className="table-wrap">
        <table className="table" aria-label="Contenido de la delivery">
          <thead>
            <tr>
              {['Ítem', 'Tipo', 'Estado', 'En la delivery', 'Comprobación'].map((h) => (
                <th key={h} scope="col">
                  {h}
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            {items.map((i) => {
              const view = CHECK_VIEW[checkItem(i)];
              return (
                <tr key={i.adoId} data-testid={`delivery-item-${i.adoId}`}>
                  <th scope="row">
                    <div className="stack">
                      <span>{i.title}</span>
                      <span className="caption">
                        {i.adoId} · {i.jira?.key ?? 'interno, sin Jira'}
                      </span>
                    </div>
                  </th>
                  <td>{i.type}</td>
                  <td>{i.state}</td>
                  <td>{LINK_LABEL[i.link]}</td>
                  <td>
                    <div className="stack" style={{ gap: 6 }}>
                      <StatusChip tone={view.tone} label={view.label} />
                      {view.note !== undefined && <span className="caption">{view.note}</span>}
                      {i.link === 'missing' && (
                        <div>
                          <Button
                            size="small"
                            onClick={() =>
                              requestPlan.mutate({
                                operation: 'delivery-relation',
                                project: delivery.project,
                                params: { item: i.adoId },
                              })
                            }
                          >
                            Añadir relación
                          </Button>
                        </div>
                      )}
                    </div>
                  </td>
                </tr>
              );
            })}
          </tbody>
        </table>
      </div>
      <div className="panel row" style={{ justifyContent: 'space-between' }}>
        <span>
          Tras el despliegue, los ítems de la delivery pasan a Deployed con un plan. En CS Level se
          te da además la lista de ítems de Jira que toca cerrar a mano.
        </span>
        <Button
          appearance="primary"
          disabled={ready === 0 || requestPlan.isPending}
          onClick={() =>
            requestPlan.mutate({
              operation: 'delivery-deployed',
              project: delivery.project,
              params: { deliveryId: delivery.id },
            })
          }
        >
          Marcar como Deployed
        </Button>
      </div>
    </section>
  );
}

function mailtoUrl(subject: string, body: string): string {
  return `mailto:?subject=${encodeURIComponent(subject)}&body=${encodeURIComponent(body)}`;
}

function EmailDraftPanel({
  delivery,
  items,
}: {
  delivery: Delivery;
  items: readonly DeliveryItem[];
}) {
  const [audience, setAudience] = useState<Audience>('client');
  const [language, setLanguage] = useState<Language>('es');
  const generate = (a: Audience, l: Language) =>
    draftEmail({ delivery, items, audience: a, language: l, signature: SIGNATURE });
  const [draft, setDraft] = useState(() => generate(audience, language));
  const [copied, setCopied] = useState(false);
  const regenerate = (a: Audience, l: Language) => {
    setAudience(a);
    setLanguage(l);
    setDraft(generate(a, l));
    setCopied(false);
  };
  const copy = async () => {
    await navigator.clipboard?.writeText(`${draft.subject}\n\n${draft.body}`);
    setCopied(true);
  };

  return (
    <section className="section" aria-labelledby="email">
      <h2 id="email">Borrador del correo</h2>
      <div className="row">
        <Field label="Para quién">
          <Select value={audience} onChange={(_, d) => regenerate(d.value as Audience, language)}>
            <option value="client">Cliente: claves de Jira</option>
            <option value="team">Equipo: números de Azure DevOps</option>
          </Select>
        </Field>
        <Field label="Idioma">
          <Select value={language} onChange={(_, d) => regenerate(audience, d.value as Language)}>
            <option value="es">Español</option>
            <option value="en">Inglés</option>
          </Select>
        </Field>
      </div>
      <Field label="Asunto">
        <span className="strong" data-testid="email-subject">
          {draft.subject}
        </span>
      </Field>
      <Field label="Cuerpo">
        <Textarea
          resize="vertical"
          rows={16}
          value={draft.body}
          onChange={(_, d) => setDraft({ ...draft, body: d.value })}
          data-testid="email-body"
        />
      </Field>
      <span className="caption">
        Para el cliente se usan el título y la clave de Jira, y lo interno no aparece. Lo que
        retoques a mano se conserva hasta que lo vuelvas a generar.
      </span>
      <div className="row">
        <Button appearance="primary" onClick={() => void copy()}>
          {copied ? 'Copiado' : 'Copiar texto'}
        </Button>
        <a href={mailtoUrl(draft.subject, draft.body)}>
          <Button>Abrir en el correo</Button>
        </a>
        <Button onClick={() => regenerate(audience, language)}>Volver a generar</Button>
      </div>
    </section>
  );
}
