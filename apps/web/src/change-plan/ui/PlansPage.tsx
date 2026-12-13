import { Button, Checkbox } from '@fluentui/react-components';
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { useState } from 'react';
import { useSearchParams } from 'react-router';
import { AsyncView, EmptyState } from '../../shared/ui/AsyncView';
import { PageHeader } from '../../shared/ui/PageHeader';
import { StatusChip } from '../../shared/ui/StatusChip';
import { outcomeLabel, outcomeOf, type AuditEntry } from '../domain/audit';
import {
  OPERATION_LABEL,
  PIPELINE,
  canStartCanary,
  minutesLeft,
  pipelineStates,
  type Plan,
} from '../domain/plan';
import { useRequestPlan } from '../published/useRequestPlan';
import { useChangePlanPort } from './ports';

const PREVIEW_ROWS = 4;

export function PlansPage() {
  const port = useChangePlanPort();
  const [params] = useSearchParams();
  const planId = params.get('plan');
  const plan = useQuery({
    queryKey: ['plan', planId ?? 'latest'],
    queryFn: () => (planId === null ? port.latest() : port.get(planId)),
  });
  return (
    <>
      <PageHeader
        title="Planes y registro"
        description="Ningún cambio se envía sin plan. Revisas el antes y el después, se prueba con un ítem y solo entonces va el resto."
      />
      <AsyncView query={plan}>
        {(current) =>
          current === null ? (
            <EmptyState text="No hay ningún plan pendiente. Los planes se calculan desde cada operación con «Calcular plan»." />
          ) : (
            <PlanReview key={current.id} plan={current} />
          )
        }
      </AsyncView>
      <AuditLog />
    </>
  );
}

function usePlanAction(action: (id: string) => Promise<Plan>) {
  const client = useQueryClient();
  return useMutation({
    mutationFn: action,
    onSuccess: (plan) => {
      client.setQueryData(['plan', plan.id], plan);
      void client.invalidateQueries({ queryKey: ['plan'] });
      void client.invalidateQueries({ queryKey: ['audit'] });
    },
  });
}

function PlanReview({ plan }: { plan: Plan }) {
  const [reviewed, setReviewed] = useState(false);
  const [showAll, setShowAll] = useState(false);
  const now = new Date();
  const rows = showAll ? plan.changes : plan.changes.slice(0, PREVIEW_ROWS);
  const states = pipelineStates(plan.stage, reviewed);

  if (plan.stage === 'discarded')
    return <EmptyState text="Plan descartado. No se ha enviado nada." />;

  return (
    <section className="section" aria-labelledby="plan-title">
      <div className="row" style={{ justifyContent: 'space-between' }}>
        <div className="stack">
          <h2 id="plan-title" className="h2">
            Plan de cambios
          </h2>
          <span className="muted">
            {OPERATION_LABEL[plan.operation]} · {plan.project} · {plan.changes.length} cambios en
            Azure DevOps, {plan.manualJira.length === 0 ? 'ninguno' : plan.manualJira.length} en
            Jira. {plan.stage === 'computed' ? 'Todavía no se ha enviado nada.' : ''}
          </span>
        </div>
        {plan.stage !== 'verified' && (
          <StatusChip tone="warning" label={`Caduca en ${minutesLeft(plan.expiresAt, now)} min`} />
        )}
      </div>
      <ol className="steps" aria-label="Fases del plan">
        {PIPELINE.map((label, i) => (
          <li key={label} data-state={states[i]}>
            {i + 1} {label}
          </li>
        ))}
      </ol>
      <ChangesTable plan={plan} rows={rows} />
      {plan.changes.length > PREVIEW_ROWS && (
        <div className="row">
          <span className="caption">
            Se ven {rows.length} de {plan.changes.length} cambios. Si alguien toca un ítem después
            de calcular el plan, su revisión deja de coincidir y Azure DevOps rechaza ese cambio.
          </span>
          <Button size="small" onClick={() => setShowAll(!showAll)}>
            {showAll ? 'Ver menos' : `Ver los ${plan.changes.length}`}
          </Button>
        </div>
      )}
      {plan.manualJira.length > 0 && (
        <div className="notice">
          <span className="strong">Para cambiar a mano en Jira:</span> {plan.manualJira.join(' · ')}
        </div>
      )}
      <PlanActions plan={plan} reviewed={reviewed} onReviewed={setReviewed} />
    </section>
  );
}

interface PlanActionsProps {
  plan: Plan;
  reviewed: boolean;
  onReviewed: (reviewed: boolean) => void;
}

/** Stage-dependent actions: review → canary → rest → verified. */
function PlanActions({ plan, reviewed, onReviewed }: PlanActionsProps) {
  const port = useChangePlanPort();
  const canary = usePlanAction((id) => port.runCanary(id));
  const rest = usePlanAction((id) => port.applyRest(id));
  const discard = usePlanAction((id) => port.discard(id));
  if (plan.stage === 'computed') {
    return (
      <div className="panel">
        <Checkbox
          checked={reviewed}
          onChange={(_, d) => onReviewed(d.checked === true)}
          label="He revisado los cambios"
        />
        <span className="caption">
          La prueba aplica un solo ítem, lo vuelve a leer y comprueba que quedó como se esperaba.
          Solo entonces se ofrece aplicar el resto. El permiso de escritura se pide en ese momento.
        </span>
        <div className="row">
          <Button
            appearance="primary"
            disabled={!canStartCanary(plan, reviewed, new Date()) || canary.isPending}
            onClick={() => canary.mutate(plan.id)}
          >
            Probar con un ítem
          </Button>
          <Button onClick={() => discard.mutate(plan.id)}>Descartar plan</Button>
        </div>
      </div>
    );
  }
  if (plan.stage === 'canary-verified') {
    return (
      <div className="panel">
        <StatusChip tone="success" label="Prueba verificada: 1 de 1" />
        <div className="row">
          <Button
            appearance="primary"
            disabled={rest.isPending}
            onClick={() => rest.mutate(plan.id)}
          >
            Aplicar el resto ({plan.changes.length - 1})
          </Button>
          <Button onClick={() => discard.mutate(plan.id)}>Parar aquí</Button>
        </div>
      </div>
    );
  }
  return (
    <div className="notice" role="status">
      <span className="strong">
        Verificado {plan.verifiedCount} de {plan.changes.length}.
      </span>{' '}
      Cada ítem se ha vuelto a leer y coincide con el plan. Queda anotado en el registro.
    </div>
  );
}

function ChangesTable({ plan, rows }: { plan: Plan; rows: Plan['changes'] }) {
  return (
    <div className="table-wrap">
      <table className="table" aria-label={`Cambios del plan ${plan.id}`}>
        <thead>
          <tr>
            {['Ítem', 'Campo', 'Antes', 'Después', 'Revisión leída'].map((h) => (
              <th key={h} scope="col">
                {h}
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {rows.map((c) => (
            <tr key={`${c.itemId}-${c.field}`}>
              <th scope="row">
                <div className="stack">
                  <span>{c.itemTitle}</span>
                  <span className="caption">
                    {c.itemType} · {c.itemId}
                  </span>
                </div>
              </th>
              <td>{c.field}</td>
              <td className="muted">{c.before}</td>
              <td className="strong">{c.after}</td>
              <td className="num">{c.revision}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

function AuditLog() {
  const port = useChangePlanPort();
  const audit = useQuery({ queryKey: ['audit'], queryFn: () => port.audit() });
  const requestPlan = useRequestPlan();
  const undo = (entry: AuditEntry) =>
    requestPlan.mutate({
      operation: 'undo',
      project: entry.project,
      params: { auditId: entry.id },
    });
  return (
    <section className="section" aria-labelledby="audit">
      <h2 id="audit">Registro</h2>
      <AsyncView
        query={audit}
        isEmpty={(d) => d.length === 0}
        emptyText="Todavía no se ha aplicado ningún plan."
      >
        {(entries) => (
          <div className="table-wrap">
            <table className="table" aria-label="Registro">
              <thead>
                <tr>
                  {['Cuándo', 'Operación', 'Proyecto', 'Cambios', 'Resultado', 'Acción'].map(
                    (h) => (
                      <th key={h} scope="col">
                        {h}
                      </th>
                    ),
                  )}
                </tr>
              </thead>
              <tbody>
                {entries.map((e) => (
                  <tr key={e.id}>
                    <td>
                      {new Date(e.at).toLocaleString('es-ES', {
                        dateStyle: 'short',
                        timeStyle: 'short',
                      })}
                    </td>
                    <td>{OPERATION_LABEL[e.operation]}</td>
                    <td>{e.project}</td>
                    <td className="num">{e.changes}</td>
                    <td>
                      <div className="stack">
                        <StatusChip
                          tone={outcomeOf(e) === 'verified' ? 'success' : 'warning'}
                          label={outcomeLabel(e)}
                        />
                        {e.rejectionReason !== undefined && (
                          <span className="caption">{e.rejectionReason}</span>
                        )}
                      </div>
                    </td>
                    <td>
                      <Button size="small" onClick={() => undo(e)}>
                        Deshacer
                      </Button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </AsyncView>
      <p className="caption" style={{ margin: 0 }}>
        El registro solo crece: no se edita ni se borra. Deshacer es otro plan, con los valores de
        antes, y pasa por la misma revisión.
      </p>
    </section>
  );
}
