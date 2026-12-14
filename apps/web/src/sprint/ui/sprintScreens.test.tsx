import { screen, waitFor, within } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { renderApp } from '../../test/renderApp';
import { ROUTES } from '../../shared/ui/routes';

function previewTotals() {
  const table = screen.getByRole('table', { name: 'Vista previa' });
  const total = within(table).getByRole('rowheader', { name: 'Total' }).closest('tr')!;
  return within(total)
    .getAllByRole('cell')
    .map((c) => c.textContent);
}

describe('REQ-UI-020 generate sprint preview', () => {
  it('REQ-UI-020 shows moves and stays per type and updates with the exceptions', async () => {
    const user = userEvent.setup();
    renderApp(ROUTES.sprintGenerate);
    const table = await screen.findByRole('table', { name: 'Vista previa' });
    const pbi = within(table).getByRole('rowheader', { name: 'PBI' }).closest('tr')!;
    expect(
      within(pbi)
        .getAllByRole('cell')
        .map((c) => c.textContent),
    ).toEqual(['6', '9']);
    expect(previewTotals()).toEqual(['19', '30']);

    await user.type(screen.getByPlaceholderText('Números de ítem'), '5174');
    await waitFor(() => expect(previewTotals()).toEqual(['18', '31']));
  });
});

describe('REQ-UI-021 generate sprint plan', () => {
  it('REQ-UI-021 cannot compute a plan without carried states', async () => {
    const user = userEvent.setup();
    renderApp(ROUTES.sprintGenerate);
    await screen.findByRole('table', { name: 'Vista previa' });
    for (const state of ['New', 'Approved', 'Committed']) {
      await user.click(screen.getByRole('checkbox', { name: state }));
    }
    expect(screen.getByRole('button', { name: 'Calcular plan' })).toBeDisabled();
  });

  it('REQ-UI-021 in CS Level opens a rollover plan for review and warns that Jira is not touched', async () => {
    const user = userEvent.setup();
    renderApp(ROUTES.sprintGenerate);
    expect(await screen.findByText(/el sprint de Jira no se toca/)).toBeInTheDocument();
    await user.click(screen.getByRole('button', { name: 'Calcular plan' }));
    expect(
      await screen.findByRole('heading', { name: 'Plan de cambios' }, { timeout: 2000 }),
    ).toBeInTheDocument();
    expect(screen.getByText(/Generar sprint · CS Level · 19 cambios/)).toBeInTheDocument();
    expect(screen.getByRole('checkbox', { name: 'He revisado los cambios' })).not.toBeChecked();
  });
});

describe('REQ-UI-022 capacity screen', () => {
  it('REQ-UI-022 shows person and team balances and warns about unestimated work', async () => {
    renderApp(ROUTES.capacity);
    const table = await screen.findByRole('table', { name: 'Capacidad por persona' });
    const row = (name: string) => within(table).getByRole('rowheader', { name }).closest('tr')!;
    const team = within(row('Equipo'))
      .getAllByRole('cell')
      .map((c) => c.textContent);
    expect(team.slice(2, 5)).toEqual(['202 h', '177 h', 'Sobran 25 h']);
    expect(row('Persona B')).toHaveTextContent('Faltan 7 h');
    expect(row('Persona D')).toHaveTextContent('Justo');
    expect(screen.getByText(/4 ítems del sprint no tienen horas/)).toBeInTheDocument();
    expect(screen.getByRole('link', { name: 'Estimar ahora' })).toHaveAttribute(
      'href',
      ROUTES.newTasks,
    );
  });
});
