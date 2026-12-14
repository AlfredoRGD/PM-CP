import { Button, Tab, TabList } from '@fluentui/react-components';
import { useQuery } from '@tanstack/react-query';
import { useState } from 'react';
import { useRequestPlan } from '../../change-plan/published/useRequestPlan';
import { AsyncView, EmptyState } from '../../shared/ui/AsyncView';
import { PageHeader } from '../../shared/ui/PageHeader';
import { StatusChip } from '../../shared/ui/StatusChip';
import {
  confirmedPairs,
  type Decision,
  type MatchingOverview,
  type PairProposal,
} from '../domain/pairs';
import { useJiraLinkPort } from './ports';

type View = 'proposals' | 'only-jira' | 'only-ado';

export function MatchingPage() {
  const port = useJiraLinkPort();
  const matching = useQuery({ queryKey: ['matching'], queryFn: () => port.matching() });
  return (
    <>
      <PageHeader
        title="Igualación de ítems"
        description="Hoy no hay enlace entre Rambla y CS Level. La consola propone parejas, tú confirmas cada una y el enlace queda guardado: en la consola y como hipervínculo en el ítem de Azure DevOps."
      />
      <AsyncView query={matching}>{(data) => <Matching data={data} />}</AsyncView>
    </>
  );
}

function Matching({ data }: { data: MatchingOverview }) {
  const [view, setView] = useState<View>('proposals');
  const [decisions, setDecisions] = useState<ReadonlyMap<string, Decision>>(new Map());
  const [internal, setInternal] = useState<ReadonlySet<number>>(new Set());
  const requestPlan = useRequestPlan();
  const decide = (key: string, decision: Decision) =>
    setDecisions(new Map(decisions).set(key, decision));
  const confirmed = confirmedPairs(data.proposals, decisions);

  return (
    <>
      <TabList selectedValue={view} onTabSelect={(_, d) => setView(d.value as View)}>
        <Tab value="proposals">Propuestas ({data.proposals.length})</Tab>
        <Tab value="only-jira">Solo en Jira ({data.onlyInJira.length})</Tab>
        <Tab value="only-ado">Solo en Azure DevOps ({data.onlyInAdo.length - internal.size})</Tab>
      </TabList>
      {view === 'proposals' && (
        <section className="section" aria-label="Parejas propuestas">
          {data.proposals.map((p) => (
            <ProposalCard
              key={p.jira.key}
              proposal={p}
              decision={decisions.get(p.jira.key)}
              onDecide={decide}
            />
          ))}
        </section>
      )}
      {view === 'only-jira' && (
        <section className="section" aria-label="Solo en Jira">
          <p className="muted" style={{ margin: 0 }}>
            El cliente lo ha pedido y en CS Level no existe todavía.
          </p>
          {data.onlyInJira.map((j) => (
            <div key={j.key} className="card row" style={{ justifyContent: 'space-between' }}>
              <div className="stack">
                <span className="caption">
                  {j.key} · {j.type} · {j.state} · {j.priority}
                </span>
                <span className="strong">{j.title}</span>
              </div>
              <Button disabled title="Se construye en la épica de nuevos ítems">
                Crear en Azure DevOps
              </Button>
            </div>
          ))}
        </section>
      )}
      {view === 'only-ado' && (
        <section className="section" aria-label="Solo en Azure DevOps">
          <p className="muted" style={{ margin: 0 }}>
            Trabajo del equipo sin contraparte en Jira. Si es interno, márcalo y deja de salir aquí.
          </p>
          {data.onlyInAdo
            .filter((a) => !internal.has(a.id))
            .map((a) => (
              <div key={a.id} className="card row" style={{ justifyContent: 'space-between' }}>
                <div className="stack">
                  <span className="caption">
                    {a.id} · {a.type} · {a.state}
                  </span>
                  <span className="strong">{a.title}</span>
                </div>
                <Button onClick={() => setInternal(new Set(internal).add(a.id))}>
                  Marcar como interno
                </Button>
              </div>
            ))}
          {data.onlyInAdo.length === internal.size && (
            <EmptyState text="Todo lo de Azure DevOps tiene pareja o está marcado como interno." />
          )}
        </section>
      )}
      <div className="panel row" style={{ justifyContent: 'space-between' }}>
        <span>
          Guardar las parejas confirmadas escribe un hipervínculo en cada ítem de Azure DevOps. Pasa
          por un plan, como cualquier otro cambio. En Jira no se escribe nada.
        </span>
        <Button
          appearance="primary"
          disabled={confirmed.length === 0 || requestPlan.isPending}
          onClick={() =>
            requestPlan.mutate({
              operation: 'link-confirm',
              project: 'CS Level',
              params: { pairs: confirmed.length },
            })
          }
        >
          Calcular plan ({confirmed.length} {confirmed.length === 1 ? 'pareja' : 'parejas'})
        </Button>
      </div>
    </>
  );
}

interface ProposalCardProps {
  proposal: PairProposal;
  decision: Decision | undefined;
  onDecide: (key: string, decision: Decision) => void;
}

function ProposalCard({ proposal: p, decision, onDecide }: ProposalCardProps) {
  return (
    <article className="card" data-testid={`proposal-${p.jira.key}`}>
      <div className="split" style={{ gap: 16 }}>
        <div className="grid" style={{ gridTemplateColumns: '1fr 1fr' }}>
          <div className="stack">
            <span className="caption">
              Jira · {p.jira.key} · {p.jira.type} · {p.jira.state} · {p.jira.priority}
            </span>
            <span className="strong">{p.jira.title}</span>
          </div>
          <div className="stack">
            <span className="caption">
              Azure DevOps · {p.ado.id} · {p.ado.type} · {p.ado.state}
              {p.ado.priority !== null && ` · prioridad ${p.ado.priority}`}
            </span>
            <span className="strong">{p.ado.title}</span>
          </div>
        </div>
        <div className="stack" style={{ gap: 8 }}>
          <StatusChip
            tone={p.confidence === 'high' ? 'success' : 'warning'}
            label={p.confidence === 'high' ? 'Coincidencia alta' : 'Coincidencia media'}
          />
          <span className="caption">
            {p.rationale}
            {p.otherCandidates > 0 && ` Hay otros ${p.otherCandidates} candidatos.`}
          </span>
        </div>
      </div>
      <div className="row">
        {decision === undefined ? (
          <>
            <Button appearance="primary" onClick={() => onDecide(p.jira.key, 'confirmed')}>
              Confirmar
            </Button>
            <Button onClick={() => onDecide(p.jira.key, 'rejected')}>No es pareja</Button>
          </>
        ) : (
          <>
            <StatusChip
              tone={decision === 'confirmed' ? 'success' : 'neutral'}
              label={decision === 'confirmed' ? 'Confirmada' : 'Descartada'}
            />
            <Button
              size="small"
              appearance="subtle"
              onClick={() =>
                onDecide(p.jira.key, decision === 'confirmed' ? 'rejected' : 'confirmed')
              }
            >
              Cambiar
            </Button>
          </>
        )}
      </div>
    </article>
  );
}
