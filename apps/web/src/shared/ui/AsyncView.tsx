import type { ReactNode } from 'react';
import { Button } from '@fluentui/react-components';

interface QueryLike<T> {
  readonly data: T | undefined;
  readonly isPending: boolean;
  readonly isError: boolean;
  readonly error: unknown;
  refetch: () => unknown;
}

interface AsyncViewProps<T> {
  query: QueryLike<T>;
  isEmpty?: (data: T) => boolean;
  emptyText?: string;
  children: (data: T) => ReactNode;
}

/** Loading, error and empty states every screen must show (REQ-UI-007). */
export function AsyncView<T>({ query, isEmpty, emptyText, children }: AsyncViewProps<T>) {
  if (query.isPending) return <LoadingSkeleton />;
  if (query.isError || query.data === undefined) {
    return <ErrorBanner error={query.error} onRetry={() => query.refetch()} />;
  }
  if (isEmpty?.(query.data)) return <EmptyState text={emptyText ?? 'No hay nada que mostrar.'} />;
  return <>{children(query.data)}</>;
}

export function LoadingSkeleton() {
  return (
    <div className="stack" aria-busy="true" aria-label="Cargando" data-testid="loading">
      <div className="skeleton" style={{ width: '60%' }} />
      <div className="skeleton" style={{ width: '90%' }} />
      <div className="skeleton" style={{ width: '75%' }} />
    </div>
  );
}

export function EmptyState({ text }: { text: string }) {
  return (
    <div className="panel" data-testid="empty-state">
      <span className="muted">{text}</span>
    </div>
  );
}

export function ErrorBanner({ error, onRetry }: { error: unknown; onRetry: () => void }) {
  const message = error instanceof Error ? error.message : 'Error desconocido';
  return (
    <div className="notice row" data-tone="danger" role="alert" data-testid="error-banner">
      <span>
        <span className="strong">No se ha podido cargar.</span> {message}
      </span>
      <Button size="small" onClick={onRetry}>
        Reintentar
      </Button>
    </div>
  );
}
