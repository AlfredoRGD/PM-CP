import { screen, within } from '@testing-library/react';
import { renderApp } from '../test/renderApp';
import { ROUTES } from '../shared/ui/routes';
import { scenarioFromUrl } from './demoServices';

describe('REQ-UI-008 named example scenarios', () => {
  it('REQ-UI-008 reads the scenario from the page address', () => {
    expect(scenarioFromUrl('?sesion=1&escenario=capacidad-excedida')).toEqual({
      signedIn: true,
      scenario: 'capacidad-excedida',
    });
    expect(scenarioFromUrl('')).toEqual({ signedIn: false, scenario: null });
  });

  it('REQ-UI-008 capacidad-excedida leaves the team with a negative balance', async () => {
    renderApp(ROUTES.capacity, { scenario: 'capacidad-excedida' });
    const table = await screen.findByRole('table', { name: 'Capacidad por persona' });
    const team = within(table).getByRole('rowheader', { name: 'Equipo' }).closest('tr')!;
    expect(team).toHaveTextContent('Faltan 55 h');
    expect(screen.getByTestId('demo-banner')).toHaveTextContent('Escenario: capacidad-excedida.');
  });

  it('REQ-UI-008 an unknown scenario loads the default data and says so', async () => {
    renderApp(ROUTES.capacity, { scenario: 'no-existe' });
    const table = await screen.findByRole('table', { name: 'Capacidad por persona' });
    const team = within(table).getByRole('rowheader', { name: 'Equipo' }).closest('tr')!;
    expect(team).toHaveTextContent('Sobran 25 h');
    expect(screen.getByTestId('demo-banner')).toHaveTextContent(
      'El escenario «no-existe» no existe',
    );
  });

  it('REQ-UI-008 delivery-incompleta flags a second item still in progress', async () => {
    renderApp(ROUTES.delivery, { scenario: 'delivery-incompleta' });
    expect(await screen.findByTestId('delivery-item-5140')).toHaveTextContent('Sigue en curso');
  });

  it('REQ-UI-008 sprint-a-medias moves most of the sprint', async () => {
    renderApp(ROUTES.sprintGenerate, { scenario: 'sprint-a-medias' });
    const table = await screen.findByRole('table', { name: 'Vista previa' });
    const total = within(table).getByRole('rowheader', { name: 'Total' }).closest('tr')!;
    expect(within(total).getAllByRole('cell')[0]).toHaveTextContent('39');
  });

  it('REQ-UI-008 parejas-dudosas shows no high-confidence match', async () => {
    renderApp(ROUTES.matching, { scenario: 'parejas-dudosas' });
    expect((await screen.findAllByText('Coincidencia media')).length).toBeGreaterThan(0);
    expect(screen.queryByText('Coincidencia alta')).not.toBeInTheDocument();
  });
});
