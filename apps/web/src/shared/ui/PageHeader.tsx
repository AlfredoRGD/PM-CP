import type { ReactNode } from 'react';

interface PageHeaderProps {
  title: string;
  description?: ReactNode;
  aside?: ReactNode;
}

export function PageHeader({ title, description, aside }: PageHeaderProps) {
  return (
    <header className="page-header">
      <div className="stack">
        <h1>{title}</h1>
        {description !== undefined && <p>{description}</p>}
      </div>
      {aside}
    </header>
  );
}
