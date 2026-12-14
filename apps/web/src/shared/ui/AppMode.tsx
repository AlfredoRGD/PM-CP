import { createContext, useContext, type ReactNode } from 'react';

export interface AppMode {
  /** True when the composition root wired in-memory demo adapters instead of the local API. */
  readonly demo: boolean;
  /** Named example scenario in use, if any. */
  readonly scenario?: string | null;
  /** Scenario asked for in the URL that does not exist. */
  readonly unknownScenario?: string | undefined;
}

const AppModeContext = createContext<AppMode>({ demo: false });

export function AppModeProvider({ mode, children }: { mode: AppMode; children: ReactNode }) {
  return <AppModeContext.Provider value={mode}>{children}</AppModeContext.Provider>;
}

export function useAppMode(): AppMode {
  return useContext(AppModeContext);
}

export function DemoBanner() {
  const { demo, scenario, unknownScenario } = useAppMode();
  if (!demo) return null;
  return (
    <div className="demo-banner" role="status" data-testid="demo-banner">
      <span className="strong">Modo demostración</span>
      <span>
        Datos de ejemplo e inventados. No hay conexión con Azure DevOps ni con Jira y nada se envía.
      </span>
      {scenario && <span>Escenario: {scenario}.</span>}
      {unknownScenario !== undefined && (
        <span>
          El escenario «{unknownScenario}» no existe; se muestran los datos de ejemplo habituales.
        </span>
      )}
    </div>
  );
}
