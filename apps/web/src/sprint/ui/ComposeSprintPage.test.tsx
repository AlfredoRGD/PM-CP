import { screen, within } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { renderApp } from '../../test/renderApp';
import { ROUTES } from '../../shared/ui/routes';

describe('REQ-SPR-002 compose screen', () => {
  it('REQ-SPR-002 toggling an item recalculates the margin', async () => {
    renderApp(ROUTES.sprintCompose);
    expect(await screen.findByTestId('margin')).toHaveTextContent(/^4 h$/);
    const row = screen.getByTestId('candidate-5132');
    await userEvent.click(within(row).getByRole('checkbox'));
    expect(screen.getByTestId('margin')).toHaveTextContent(/^28 h$/);
    expect(screen.getByTestId('candidate-5166')).toHaveTextContent('Decide tú');
  });
});

describe('REQ-UI-023 new tasks screen', () => {
  it('REQ-UI-023 flags tasks without support and totals the hours', async () => {
    renderApp(ROUTES.newTasks);
    const unsupported = await screen.findByTestId('task-t4');
    expect(unsupported).toHaveTextContent('Sin apoyo');
    expect(screen.getByTestId('task-t1')).toHaveTextContent(
      '3 tareas parecidas ya cerradas: 5, 6, 8 h.',
    );
    expect(screen.getByRole('table', { name: 'Tareas propuestas' })).toHaveTextContent(
      'Quedan 20 h del ítem sin repartir',
    );
  });
});
