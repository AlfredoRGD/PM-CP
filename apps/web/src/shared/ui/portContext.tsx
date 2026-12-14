import { createContext, useContext, type ReactNode } from 'react';

/**
 * Creates a typed React context for one application port, so each screen depends on the
 * port interface and the composition root decides which adapter backs it.
 */
export function createPortContext<Port>(portName: string) {
  const Context = createContext<Port | null>(null);
  function PortProvider({ value, children }: { value: Port; children: ReactNode }) {
    return <Context.Provider value={value}>{children}</Context.Provider>;
  }
  function usePort(): Port {
    const port = useContext(Context);
    if (port === null) throw new Error(`${portName} is not provided by the composition root`);
    return port;
  }
  return [PortProvider, usePort] as const;
}
