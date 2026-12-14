import type { ReactNode } from 'react';
import { Navigate } from 'react-router';
import { ROUTES } from '../../shared/ui/routes';
import { ErrorBanner, LoadingSkeleton } from '../../shared/ui/AsyncView';
import { SessionExpiredDialog } from './SessionExpiredDialog';
import { useSession } from './useSession';

/** Screens other than the login require a session (REQ-UI-003). */
export function RequireSession({ children }: { children: ReactNode }) {
  const session = useSession();
  if (session.isPending) return <LoadingSkeleton />;
  // An unreadable session is an error to retry, not a sign-out (REQ-API-005).
  if (session.isError)
    return <ErrorBanner error={session.error} onRetry={() => session.refetch()} />;
  if (!session.data) return <Navigate to={ROUTES.login} replace />;
  return (
    <>
      {children}
      <SessionExpiredDialog />
    </>
  );
}
