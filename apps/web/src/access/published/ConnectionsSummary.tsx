import { useQuery } from '@tanstack/react-query';
import { Link } from 'react-router';
import { ROUTES } from '../../shared/ui/routes';
import { StatusChip } from '../../shared/ui/StatusChip';
import { allUsable } from '../domain/connection';
import { useConnectionsPort } from '../ui/ports';

/** Compact connection state for other screens' headers; links to Conexiones. */
export function ConnectionsSummary() {
  const port = useConnectionsPort();
  const connections = useQuery({ queryKey: ['connections'], queryFn: () => port.list() });
  const ok = connections.data !== undefined && allUsable(connections.data);
  const label = connections.isPending
    ? 'Comprobando conexiones…'
    : ok
      ? 'Conexiones comprobadas'
      : 'Revisa las conexiones';
  return (
    <Link to={ROUTES.connections} style={{ textDecoration: 'none' }}>
      <StatusChip
        tone={connections.isPending ? 'neutral' : ok ? 'success' : 'warning'}
        label={label}
      />
    </Link>
  );
}
