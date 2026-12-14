import { NavLink, Outlet } from 'react-router';
import { NAVIGATION } from './routes';
import { DemoBanner } from './AppMode';

export function AppShell() {
  return (
    <div className="shell">
      <nav className="nav" aria-label="Secciones">
        <div className="nav-brand">
          <span className="nav-logo" aria-hidden="true">
            PM
          </span>
          <span>Consola PM</span>
        </div>
        {NAVIGATION.map((group) => (
          <div key={group.label ?? 'root'} className="stack">
            {group.label !== null && <span className="nav-group">{group.label}</span>}
            {group.entries.map((entry) => (
              <NavLink key={entry.to} to={entry.to} end className="nav-link">
                {entry.label}
              </NavLink>
            ))}
          </div>
        ))}
      </nav>
      <main className="main">
        <DemoBanner />
        <Outlet />
      </main>
    </div>
  );
}
