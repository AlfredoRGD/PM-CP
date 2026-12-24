import {
  Button,
  Dialog,
  DialogActions,
  DialogBody,
  DialogContent,
  DialogSurface,
  DialogTitle,
} from '@fluentui/react-components';
import { useEffect, useState } from 'react';
import { useSessionPort } from './ports';
import { useSignIn } from './useSession';

/**
 * Asks to sign in again over the current screen when the session expires (REQ-ACC-002).
 * The screen underneath stays mounted, so what the user was typing is kept.
 */
export function SessionExpiredDialog() {
  const port = useSessionPort();
  const signIn = useSignIn();
  const [expired, setExpired] = useState(false);
  useEffect(() => port.onExpired(() => setExpired(true)), [port]);
  return (
    <Dialog open={expired} modalType="alert">
      <DialogSurface>
        <DialogBody>
          <DialogTitle>Tu sesión ha caducado</DialogTitle>
          <DialogContent>
            Vuelve a entrar con tu cuenta de Airplane Solutions. Esta pantalla y lo que estabas
            escribiendo se conservan.
            {signIn.isError && (
              <p className="notice" data-tone="danger" role="alert">
                {signIn.error.message}
              </p>
            )}
          </DialogContent>
          <DialogActions>
            <Button
              appearance="primary"
              disabled={signIn.isPending}
              onClick={() => signIn.mutate(undefined, { onSuccess: () => setExpired(false) })}
            >
              Volver a entrar
            </Button>
          </DialogActions>
        </DialogBody>
      </DialogSurface>
    </Dialog>
  );
}
