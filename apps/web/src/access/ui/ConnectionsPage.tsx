import { Avatar, Button } from '@fluentui/react-components';
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { PageHeader } from '../../shared/ui/PageHeader';
import { StatusChip } from '../../shared/ui/StatusChip';
import { AsyncView } from '../../shared/ui/AsyncView';
import { connectionStatusView, type Connection } from '../domain/connection';
import { ConnectionSetup } from './ConnectionSetup';
import { useConnectionsPort } from './ports';
import { useSession, useSignOut } from './useSession';

const CONNECTIONS_KEY = ['connections'] as const;

function useCheckConnection() {
  const port = useConnectionsPort();
  const client = useQueryClient();
  return useMutation({
    mutationFn: (id: string) => port.check(id),
    onSuccess: (updated) =>
      client.setQueryData<readonly Connection[]>(CONNECTIONS_KEY, (list) =>
        list?.map((c) => (c.id === updated.id ? updated : c)),
      ),
  });
}

export function ConnectionsPage() {
  const port = useConnectionsPort();
  const connections = useQuery({ queryKey: CONNECTIONS_KEY, queryFn: () => port.list() });
  const check = useCheckConnection();
  const checkAll = () => connections.data?.forEach((c) => check.mutate(c.id));

  return (
    <>
      <PageHeader
        title="Conexiones y permisos"
        description="Tu sesión de Airplane Solutions es la llave. De ella cuelgan los accesos a cada Azure DevOps y a Jira, cada uno con su permiso."
      />
      <SessionCard />
      <section className="section" aria-labelledby="accesses">
        <div className="row" style={{ justifyContent: 'space-between' }}>
          <h2 id="accesses" className="h2">
            Accesos asociados a esta sesión
          </h2>
          <Button onClick={checkAll} disabled={check.isPending}>
            Comprobar todas ahora
          </Button>
        </div>
        <AsyncView
          query={connections}
          isEmpty={(d) => d.length === 0}
          emptyText="No hay accesos configurados."
        >
          {(list) => <ConnectionsTable list={list} onCheck={(id) => check.mutate(id)} />}
        </AsyncView>
        <p className="caption" style={{ margin: 0 }}>
          Antes de cada operación la consola vuelve a comprobar las conexiones que esa operación
          necesita. Si una falla, la operación no arranca.
        </p>
      </section>
      <ConnectionSetup />
      <PermissionsExplainer />
    </>
  );
}

function SessionCard() {
  const session = useSession();
  const signOut = useSignOut();
  if (!session.data) return null;
  return (
    <div className="card row" style={{ justifyContent: 'space-between' }}>
      <div className="row">
        <Avatar name={session.data.displayName} initials={session.data.initials} color="brand" />
        <div className="stack">
          <span className="strong">{session.data.displayName}</span>
          <span className="caption">
            Cuenta de {session.data.organization}
            {session.data.secondFactorDone &&
              ' · verificación en dos pasos hecha en este inicio de sesión'}
          </span>
        </div>
      </div>
      <div className="row">
        <StatusChip tone="success" label="Sesión activa" />
        <Button onClick={() => signOut.mutate()}>Cerrar sesión</Button>
      </div>
    </div>
  );
}

function ConnectionsTable({
  list,
  onCheck,
}: {
  list: readonly Connection[];
  onCheck: (id: string) => void;
}) {
  return (
    <div className="table-wrap">
      <table className="table">
        <thead>
          <tr>
            {['Sistema', 'Proyectos', 'Cómo se accede', 'Permiso', 'Estado', 'Acción'].map((h) => (
              <th key={h} scope="col">
                {h}
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {list.map((c) => (
            <ConnectionRow key={c.id} connection={c} onCheck={onCheck} />
          ))}
        </tbody>
      </table>
    </div>
  );
}

function ConnectionRow({
  connection: c,
  onCheck,
}: {
  connection: Connection;
  onCheck: (id: string) => void;
}) {
  const view = connectionStatusView(c.status);
  return (
    <tr data-testid={`connection-${c.id}`}>
      <th scope="row">
        <div className="stack">
          <span className="strong">{c.system}</span>
          <span className="caption">{c.scope}</span>
        </div>
      </th>
      <td>{c.projects.join(', ')}</td>
      <td>
        <div className="stack">
          <span>{c.accessMethod}</span>
          <span className="caption">{c.accessDetail}</span>
        </div>
      </td>
      <td>
        <div className="stack">
          <span>{c.permission}</span>
          <span className="caption">{c.permissionDetail}</span>
        </div>
      </td>
      <td>
        <div className="stack">
          <StatusChip tone={view.tone} label={view.label} />
          {c.reason !== undefined && <span className="caption">{c.reason}</span>}
        </div>
      </td>
      <td>
        <Button size="small" onClick={() => onCheck(c.id)}>
          {c.renewable && c.status === 'expired' ? 'Renovar' : 'Probar'}
        </Button>
      </td>
    </tr>
  );
}

function PermissionsExplainer() {
  return (
    <section className="panel" aria-labelledby="perms">
      <h2 id="perms" className="h2">
        Qué permiso se pide y cuándo
      </h2>
      <div className="grid">
        <div className="stack">
          <span className="strong">Lectura en Azure DevOps</span>
          <span>
            Ámbito <code>vso.work</code>. Se pide al iniciar sesión y basta para consultar ítems,
            sprints, estados y capacidad.
          </span>
        </div>
        <div className="stack">
          <span className="strong">Escritura en Azure DevOps</span>
          <span>
            Ámbito <code>vso.work_write</code>. Se pide solo dentro de «Aplicar plan». Ese token no
            se guarda y caduca en una hora.
          </span>
        </div>
        <div className="stack">
          <span className="strong">Jira</span>
          <span>
            Token de solo lectura. Lo que haya que cambiar en Jira se lista para hacerlo a mano.
          </span>
        </div>
      </div>
      <div className="notice" data-tone="warning">
        <span className="strong">Por comprobar antes de usar sistemas reales:</span> que airpricing
        esté enlazada al directorio de Airplane Solutions; que Iberia Express deje a un invitado
        autorizar la aplicación; que su acceso condicional acepte tu verificación; quién registra la
        aplicación en Microsoft Entra. Si algo no sale, esa conexión pasa a un token personal en el
        llavero.
      </div>
    </section>
  );
}
