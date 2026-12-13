import { screen, within } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { renderApp } from '../../test/renderApp';
import { ROUTES } from '../../shared/ui/routes';

describe('REQ-UI-010 matching screen', () => {
  it('REQ-UI-010 the plan button counts only confirmed pairs', async () => {
    renderApp(ROUTES.matching);
    const card = await screen.findByTestId('proposal-J-214');
    expect(screen.getByRole('button', { name: 'Calcular plan (0 parejas)' })).toBeDisabled();
    await userEvent.click(within(card).getByRole('button', { name: 'Confirmar' }));
    expect(screen.getByRole('button', { name: 'Calcular plan (1 pareja)' })).toBeEnabled();
  });
});

describe('REQ-UI-011 coherence screen', () => {
  it('REQ-UI-011 an unclassified state cannot be compared and links to the dictionary', async () => {
    renderApp(ROUTES.stateCoherence);
    const row = await screen.findByTestId('coherence-J-209');
    expect(row).toHaveTextContent('«Blocked» no está en el diccionario');
    expect(within(row).getByRole('link', { name: 'Clasificar estado' })).toHaveAttribute(
      'href',
      ROUTES.stateDictionary,
    );
    expect(screen.queryByTestId('coherence-J-214')).toBeNull();
  });
});

describe('REQ-UI-012 dictionary screen', () => {
  it('REQ-UI-012 classifying a state empties the unclassified list and enables saving', async () => {
    renderApp(ROUTES.stateDictionary);
    const select = await screen.findByRole('combobox', { name: 'Significado para Blocked' });
    expect(screen.getByRole('button', { name: 'Guardar diccionario' })).toBeDisabled();
    await userEvent.selectOptions(select, 'doing');
    expect(screen.getByText('Todos los estados están clasificados')).toBeInTheDocument();
    expect(screen.getByRole('button', { name: 'Guardar diccionario' })).toBeEnabled();
  });
});

describe('REQ-UI-013 field map screen', () => {
  it('REQ-UI-013 shows undecided mappings', async () => {
    renderApp(ROUTES.fieldMap);
    expect(await screen.findByText('1 por decidir')).toBeInTheDocument();
    expect(screen.getByRole('table', { name: 'Correspondencia de campos' })).toHaveTextContent(
      'System.AssignedTo',
    );
  });
});
