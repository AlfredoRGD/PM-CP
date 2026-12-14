import { createContext, useContext, type ReactNode } from 'react';

export interface AppMode {
  /** True when the composition root wired in-memory demo adapters instead of the local API. */
  readonly demo: boolean;
  /** Named example scenario in use, if any. */
  readonly scenario?: string | null;
  /** True when the local API runs against the simulator (demo-API mode, REQ-API-014). */
  readonly simulator?: boolean;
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
  const { demo, simulator, scenario, unknownScenario } = useAppMode();
  if (simulator === true) {
    return (
      <div className="demo-banner" role="status" data-testid="demo-banner">
        <span className="strong">Modo demostración</span>
        <span>
          API local conectada al simulador: datos ficticios. Nada llega a Azure DevOps ni a Jira.
        </span>
      </div>
    );
  }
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
