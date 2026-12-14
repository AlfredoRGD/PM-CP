import { screen, waitFor, within } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { renderApp } from '../../test/renderApp';
import { ROUTES } from '../../shared/ui/routes';

describe('REQ-UI-041 every operation ends in a plan', () => {
  it('REQ-UI-041 "Calcular plan" opens the plan for review; apply only after review, canary first', async () => {
    const user = userEvent.setup();
    renderApp(ROUTES.sprintGenerate);
    await user.click(await screen.findByRole('button', { name: 'Calcular plan' }));
    expect(
      await screen.findByRole('heading', { name: 'Plan de cambios' }, { timeout: 2000 }),
    ).toBeInTheDocument();
    expect(screen.getByText(/Generar sprint · CS Level · 19 cambios/)).toBeInTheDocument();

    const canary = screen.getByRole('button', { name: 'Probar con un ítem' });
    expect(canary).toBeDisabled();
    await user.click(screen.getByRole('checkbox', { name: 'He revisado los cambios' }));
    expect(canary).toBeEnabled();
    await user.click(canary);
    const rest = await screen.findByRole(
      'button',
      { name: 'Aplicar el resto (18)' },
      { timeout: 2000 },
    );
    await user.click(rest);
    expect(
      await screen.findByText('Verificado 19 de 19.', {}, { timeout: 2000 }),
    ).toBeInTheDocument();
    const audit = screen.getByRole('table', { name: 'Registro' });
    await waitFor(() =>
      expect(within(audit).getAllByText('Generar sprint').length).toBeGreaterThan(0),
    );
  });
});

describe('REQ-UI-042 audit log', () => {
  it('REQ-UI-042 shows partial applies with the rejection reason', async () => {
    renderApp(ROUTES.plans);
    const audit = await screen.findByRole('table', { name: 'Registro' });
    expect(audit).toHaveTextContent('4 aplicados, 1 rechazado');
    expect(audit).toHaveTextContent('El ítem había cambiado desde el plan');
    expect(await screen.findByText(/No hay ningún plan pendiente/)).toBeInTheDocument();
  });
});
