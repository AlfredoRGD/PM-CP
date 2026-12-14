import { Button, Field, Select, Tab, TabList } from '@fluentui/react-components';
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { useState } from 'react';
import { AsyncView } from '../../shared/ui/AsyncView';
import { PageHeader } from '../../shared/ui/PageHeader';
import { StatusChip, type Tone } from '../../shared/ui/StatusChip';
import {
  PAIR_KIND_LABEL,
  classify,
  type DoneFor,
  type PairKind,
  type StateDictionary,
} from '../domain/dictionary';
import { useJiraLinkPort } from './ports';

const DONE_VIEW: Record<DoneFor, { tone: Tone; label: string }> = {
  none: { tone: 'neutral', label: 'No' },
  team: { tone: 'info', label: 'Solo para el equipo' },
  both: { tone: 'success', label: 'Para los dos' },
  'not-applicable': { tone: 'neutral', label: 'No aplica' },
};

export function DictionaryPage() {
  const port = useJiraLinkPort();
  const [kind, setKind] = useState<PairKind>('pbi-story');
  const dictionary = useQuery({
    queryKey: ['dictionary', kind],
    queryFn: () => port.dictionary(kind),
  });
  return (
    <>
      <PageHeader
        title="Diccionario de estados"
        description="Los estados de CS Level y los de Rambla no se llaman igual ni significan lo mismo. Aquí decides a qué equivale cada uno. La coherencia de estados se calcula con esta tabla y con nada más."
      />
      <TabList selectedValue={kind} onTabSelect={(_, d) => setKind(d.value as PairKind)}>
        {(Object.keys(PAIR_KIND_LABEL) as PairKind[]).map((k) => (
          <Tab key={k} value={k}>
            {PAIR_KIND_LABEL[k]}
          </Tab>
        ))}
      </TabList>
      <AsyncView query={dictionary}>
        {(d) => <DictionaryEditor key={d.pairKind} initial={d} />}
      </AsyncView>
    </>
  );
}

function DictionaryEditor({ initial }: { initial: StateDictionary }) {
  const port = useJiraLinkPort();
  const client = useQueryClient();
  const [draft, setDraft] = useState(initial);
  const [lastSaved, setLastSaved] = useState(initial);
  const save = useMutation({
    mutationFn: (d: StateDictionary) => port.saveDictionary(d),
    onSuccess: (saved, sent) => {
      setLastSaved(sent);
      client.setQueryData(['dictionary', saved.pairKind], saved);
      void client.invalidateQueries({ queryKey: ['linked-pairs'] });
    },
  });
  const dirty = draft !== lastSaved;

  return (
    <>
      <div className="row">
        <Button disabled title="Disponible cuando exista la conexión real">
          Leer estados de los dos sistemas
        </Button>
        <Button
          appearance="primary"
          disabled={!dirty || save.isPending}
          onClick={() => save.mutate(draft)}
        >
          {save.isSuccess && !dirty ? 'Guardado' : 'Guardar diccionario'}
        </Button>
      </div>
      <div className="table-wrap">
        <table className="table" aria-label="Diccionario">
          <thead>
            <tr>
              {[
                'Significado común',
                'Azure DevOps · CS Level',
                'Jira · Rambla',
                'Qué quiere decir',
                '¿Cuenta como hecho?',
              ].map((h) => (
                <th key={h} scope="col">
                  {h}
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            {draft.meanings.map((m) => (
              <tr key={m.id}>
                <th scope="row" className="strong">
                  {m.label}
                </th>
                <td>
                  {m.ado.join(' · ') || <span className="muted">Sin estado equivalente</span>}
                </td>
                <td>
                  {m.jira.join(' · ') || <span className="muted">Sin estado equivalente</span>}
                </td>
                <td>{m.description}</td>
                <td>
                  <StatusChip tone={DONE_VIEW[m.doneFor].tone} label={DONE_VIEW[m.doneFor].label} />
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      <div className="split">
        <section className="panel" aria-labelledby="done-meaning">
          <h2 id="done-meaning" className="h2">
            Qué significa «hecho» en cada lado
          </h2>
          <dl className="stack" style={{ margin: 0, gap: 8 }}>
            <div>
              <dt className="strong">Done en Azure DevOps</dt>
              <dd style={{ margin: 0 }}>Terminado por el equipo: integrado y probado en SBX.</dd>
            </div>
            <div>
              <dt className="strong">Deployed en Azure DevOps</dt>
              <dd style={{ margin: 0 }}>Desplegado en producción.</dd>
            </div>
            <div>
              <dt className="strong">Done en Jira</dt>
              <dd style={{ margin: 0 }}>Aceptado por el cliente.</dd>
            </div>
          </dl>
          <span className="caption">
            Por eso el Done de Azure DevOps equivale al In Review de Jira, y no a su Done.
          </span>
        </section>
        <Unclassified draft={draft} onChange={setDraft} />
      </div>
      <p className="caption" style={{ margin: 0 }}>
        Los nombres de los estados se leen de cada sistema; aquí solo decides a qué equivalen. Hay
        un diccionario por cada pareja de tipos, y cada cambio queda fechado en el registro.
      </p>
    </>
  );
}

function Unclassified({
  draft,
  onChange,
}: {
  draft: StateDictionary;
  onChange: (d: StateDictionary) => void;
}) {
  return (
    <section className="panel" aria-labelledby="unclassified">
      <h2 id="unclassified" className="h2">
        Estados sin clasificar
      </h2>
      <span className="caption">
        Existen en un sistema y no están en el diccionario. Mientras haya alguno, la coherencia no
        se calcula para los ítems que lo usan: la consola no adivina.
      </span>
      {draft.unclassified.length === 0 && (
        <StatusChip tone="success" label="Todos los estados están clasificados" />
      )}
      {draft.unclassified.map((u) => (
        <div key={`${u.side}-${u.state}`} className="card">
          <span className="strong">{u.state}</span>
          <span className="caption">
            {u.side === 'jira' ? 'Jira' : 'Azure DevOps'} · lo usa
            {u.usedByLinkedItems === 1 ? '' : 'n'} {u.usedByLinkedItems} ítem
            {u.usedByLinkedItems === 1 ? '' : 's'} enlazado{u.usedByLinkedItems === 1 ? '' : 's'}
          </span>
          <Field label={`Significado para ${u.state}`}>
            <Select
              defaultValue=""
              onChange={(_, d) => d.value !== '' && onChange(classify(draft, u, d.value))}
            >
              <option value="" disabled>
                Elegir significado…
              </option>
              {draft.meanings.map((m) => (
                <option key={m.id} value={m.id}>
                  {m.label}
                </option>
              ))}
            </Select>
          </Field>
        </div>
      ))}
    </section>
  );
}
