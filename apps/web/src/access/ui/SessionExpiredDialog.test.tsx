import { screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { act } from 'react';
import { renderApp } from '../../test/renderApp';
import { ROUTES } from '../../shared/ui/routes';
import type { SessionPort } from '../application/ports';

describe('REQ-ACC-002 inline session expiry', () => {
  it('REQ-ACC-002 asks to sign in over the screen and keeps the screen and its inputs', async () => {
    const user = userEvent.setup();
    const session = {
      displayName: 'Persona',
      initials: 'P',
      organization: 'Org',
      secondFactorDone: true,
    };
    let expire = () => {};
    const port: SessionPort = {
      current: () => Promise.resolve(session),
      signIn: () => Promise.resolve(session),
      signOut: () => Promise.resolve(),
      onExpired: (listener) => {
        expire = listener;
        return () => {};
      },
    };
    const { router } = renderApp(ROUTES.sprintGenerate, { override: { session: port } });
    const exceptions = await screen.findByPlaceholderText('Números de ítem');
    await user.type(exceptions, '5174');

    act(() => expire());
    expect(await screen.findByRole('alertdialog', { name: 'Tu sesión ha caducado' })).toBeVisible();
    await user.click(screen.getByRole('button', { name: 'Volver a entrar' }));

    await screen.findByRole('heading', { name: 'Generar sprint' });
    await vi.waitFor(() => expect(screen.queryByRole('alertdialog')).not.toBeInTheDocument(), {
      timeout: 2000,
    });
    expect(router.state.location.pathname).toBe(ROUTES.sprintGenerate);
    expect(screen.getByPlaceholderText('Números de ítem')).toHaveValue('5174');
  });
});
