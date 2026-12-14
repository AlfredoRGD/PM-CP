import { Button } from '@fluentui/react-components';
import { useQuery } from '@tanstack/react-query';
import { AsyncView } from '../../shared/ui/AsyncView';
import { PageHeader } from '../../shared/ui/PageHeader';
import { StatusChip } from '../../shared/ui/StatusChip';
import { pendingDecisions, situationView, type FieldMap, type ValueRow } from '../domain/fieldMap';
import { useJiraLinkPort } from './ports';

export function FieldMapPage() {
  const port = useJiraLinkPort();
  const map = useQuery({ queryKey: ['field-map'], queryFn: () => port.fieldMap() });
  return (
    <>
      <PageHeader
        title="Homologación de campos"
        description="La plantilla de CS Level y la de Rambla no tienen los mismos campos. Esta tabla dice qué campo corresponde a cuál, cómo se convierte el valor y dónde no hay equivalencia."
      />
      <AsyncView query={map}>{(data) => <FieldMapView map={data} />}</AsyncView>
    </>
  );
}

function FieldMapView({ map }: { map: FieldMap }) {
  const pending = pendingDecisions(map);
  return (
    <>
      <div className="row">
        <Button disabled title="Disponible cuando exista la conexión real">
          Leer campos de los dos sistemas
        </Button>
        {pending > 0 && <StatusChip tone="danger" label={`${pending} por decidir`} />}
      </div>
      <div className="table-wrap">
        <table className="table" aria-label="Correspondencia de campos">
          <thead>
            <tr>
              {[
                'Concepto',
                'Azure DevOps · CS Level',
                'Jira · Rambla',
                'Cómo se convierte',
                'Situación',
              ].map((h) => (
                <th key={h} scope="col">
                  {h}
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            {map.fields.map((f) => {
              const view = situationView(f.situation);
              return (
                <tr key={f.concept}>
                  <th scope="row" className="strong">
                    {f.concept}
                  </th>
                  <td>
                    <div className="stack">
                      <span className="mono">{f.ado}</span>
                      {f.adoNote !== undefined && <span className="caption">{f.adoNote}</span>}
                    </div>
                  </td>
                  <td>
                    <div className="stack">
                      <span className="mono">{f.jira}</span>
                      {f.jiraNote !== undefined && <span className="caption">{f.jiraNote}</span>}
                    </div>
                  </td>
                  <td>{f.conversion}</td>
                  <td>
                    <StatusChip tone={view.tone} label={view.label} />
                  </td>
                </tr>
              );
            })}
          </tbody>
        </table>
      </div>
      <div className="grid">
        <ValueTable title="Tabla de prioridad" rows={map.priority} />
        <ValueTable title="Tabla de tipos" rows={map.types} />
      </div>
      <p className="caption" style={{ margin: 0 }}>
        Ejemplo con la plantilla Scrum estándar y los campos de Jira por defecto. Los reales se leen
        de cada proyecto; los campos personalizados aparecen como «sin homologar», igual que los
        estados sin clasificar.
      </p>
    </>
  );
}

function ValueTable({ title, rows }: { title: string; rows: readonly ValueRow[] }) {
  return (
    <section className="section" aria-label={title}>
      <h2>{title}</h2>
      <div className="table-wrap">
        <table className="table" style={{ minWidth: 360 }}>
          <thead>
            <tr>
              {['Jira', 'Azure DevOps', 'Nota'].map((h) => (
                <th key={h} scope="col">
                  {h}
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            {rows.map((r) => (
              <tr key={r.jira}>
                <th scope="row">{r.jira}</th>
                <td>{r.ado}</td>
                <td className="caption">{r.note ?? ''}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </section>
  );
}
